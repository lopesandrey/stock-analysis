"""
Unified price service - in-memory cache with TTL.

Centralizes price fetching (current and historical) via yfinance,
with a simple dict cache to avoid repeated calls.
"""

import time
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd


# Cache: key -> (value, timestamp)
_price_cache: dict = {}

# TTL in seconds
CURRENT_PRICE_TTL = 300  # 5 minutes
HISTORICAL_PRICE_TTL = 86400  # 24 hours (historical price does not change)


def _cache_get(key: str, ttl: int) -> Optional[float]:
    """Return the cached value if still valid, otherwise None."""
    entry = _price_cache.get(key)
    if entry is None:
        return None
    value, ts = entry
    if time.time() - ts > ttl:
        del _price_cache[key]
        return None
    return value


def _cache_set(key: str, value: float):
    """Armazena valor no cache."""
    _price_cache[key] = (value, time.time())


def get_current_price(ticker: str) -> Optional[float]:
    """
    Fetch the current price of a stock via yfinance with a 5-minute cache.

    Args:
        ticker: Stock ticker (without .SA)

    Returns:
        Current price or None if not found
    """
    cache_key = f"current:{ticker.upper()}"
    cached = _cache_get(cache_key, CURRENT_PRICE_TTL)
    if cached is not None:
        return cached

    try:
        import yfinance as yf

        symbol = ticker if ticker.endswith(".SA") else ticker + ".SA"
        tk = yf.Ticker(symbol)
        hist = tk.history(period="1d")

        if hist.empty:
            return None

        price = float(hist.iloc[-1]["Close"])
        if price > 0:
            _cache_set(cache_key, price)
            return price
        return None
    except Exception as e:
        print(f"[PriceService] Erro ao buscar preço atual de {ticker}: {e}")
        return None


def get_historical_price(ticker: str, target_date: datetime) -> Optional[float]:
    """
    Fetch the historical closing price via yfinance for a specific date.

    Args:
        ticker: Stock ticker (without .SA)
        target_date: Target date to fetch the price for

    Returns:
        Closing price closest to the target date, or None if not found
    """
    cache_key = f"hist:{ticker.upper()}:{target_date.strftime('%Y-%m-%d')}"
    cached = _cache_get(cache_key, HISTORICAL_PRICE_TTL)
    if cached is not None:
        return cached

    try:
        import yfinance as yf

        symbol = ticker if ticker.endswith(".SA") else ticker + ".SA"
        start = target_date - timedelta(days=1)
        end = target_date + timedelta(days=2)

        hist = yf.Ticker(symbol).history(start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"))

        if hist.empty:
            return None

        # Get the close closest to target_date
        target_ts = pd.Timestamp(target_date).tz_localize(hist.index.tz) if hist.index.tz else pd.Timestamp(target_date)
        idx = hist.index.get_indexer([target_ts], method="nearest")[0]
        if idx < 0 or idx >= len(hist):
            return None

        close = hist.iloc[idx]["Close"]
        price = float(close) if close and close > 0 else None
        if price is not None:
            _cache_set(cache_key, price)
        return price
    except Exception as e:
        print(f"[PriceService] Erro ao buscar preço histórico de {ticker} em {target_date.date()}: {e}")
        return None


def clear_cache():
    """Clear the whole price cache."""
    _price_cache.clear()
