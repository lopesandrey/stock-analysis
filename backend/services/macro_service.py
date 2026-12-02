"""
Macro Context Service - Macroeconomic data to contextualize analyses

Fetches IBOV, USD/BRL and Selic rate data to enrich
the analysis of individual stocks with market context.

Data is cached for 1 hour to avoid excessive requests.
"""

import time
from datetime import datetime
from typing import Dict, Optional
from dataclasses import dataclass, asdict

import yfinance as yf


# Global cache for macro data (1 hour)
_macro_cache: Dict[str, tuple] = {}
MACRO_CACHE_TTL = 3600  # 1 hour


@dataclass
class MacroData:
    """Collected macroeconomic data."""
    # IBOV
    ibov_price: Optional[float] = None
    ibov_change_1d: Optional[float] = None
    ibov_change_5d: Optional[float] = None
    ibov_change_20d: Optional[float] = None
    ibov_sma20: Optional[float] = None
    ibov_sma50: Optional[float] = None
    ibov_rsi: Optional[float] = None
    ibov_regime: str = "UNKNOWN"  # BULLISH, BEARISH, RANGING

    # USD/BRL
    usd_brl: Optional[float] = None
    usd_change_5d: Optional[float] = None
    usd_regime: str = "UNKNOWN"  # RISING, FALLING, STABLE

    # Timestamp
    fetched_at: str = ""

    def to_dict(self) -> Dict:
        return asdict(self)


def _calculate_rsi(prices: list, period: int = 14) -> Optional[float]:
    """Calculate simple RSI for a list of prices."""
    if len(prices) < period + 1:
        return None
    deltas = [prices[i] - prices[i - 1] for i in range(1, len(prices))]
    gains = [d if d > 0 else 0 for d in deltas[-period:]]
    losses = [-d if d < 0 else 0 for d in deltas[-period:]]
    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return round(100 - (100 / (1 + rs)), 1)


def get_macro_data(use_cache: bool = True) -> Optional[MacroData]:
    """
    Fetch macroeconomic data (IBOV, USD/BRL).

    Args:
        use_cache: Whether to use the cache (TTL of 1 hour)

    Returns:
        MacroData with market data or None if it fails
    """
    cache_key = "macro_data"

    if use_cache and cache_key in _macro_cache:
        data, timestamp = _macro_cache[cache_key]
        if time.time() - timestamp < MACRO_CACHE_TTL:
            return data

    try:
        macro = MacroData(fetched_at=datetime.now().isoformat())

        # --- IBOV ---
        try:
            ibov = yf.Ticker("^BVSP")
            hist = ibov.history(period="3mo", interval="1d")

            if len(hist) > 0:
                closes = hist["Close"].tolist()
                macro.ibov_price = round(closes[-1], 2)

                # Returns
                if len(closes) >= 2:
                    macro.ibov_change_1d = round(
                        ((closes[-1] - closes[-2]) / closes[-2]) * 100, 2
                    )
                if len(closes) >= 6:
                    macro.ibov_change_5d = round(
                        ((closes[-1] - closes[-6]) / closes[-6]) * 100, 2
                    )
                if len(closes) >= 21:
                    macro.ibov_change_20d = round(
                        ((closes[-1] - closes[-21]) / closes[-21]) * 100, 2
                    )

                # Averages
                if len(closes) >= 20:
                    macro.ibov_sma20 = round(sum(closes[-20:]) / 20, 2)
                if len(closes) >= 50:
                    macro.ibov_sma50 = round(sum(closes[-50:]) / 50, 2)

                # RSI
                macro.ibov_rsi = _calculate_rsi(closes)

                # IBOV regime
                if macro.ibov_sma20 and macro.ibov_sma50:
                    if closes[-1] > macro.ibov_sma20 > macro.ibov_sma50:
                        macro.ibov_regime = "BULLISH"
                    elif closes[-1] < macro.ibov_sma20 < macro.ibov_sma50:
                        macro.ibov_regime = "BEARISH"
                    else:
                        macro.ibov_regime = "RANGING"
        except Exception as e:
            print(f"Erro ao buscar IBOV: {e}")

        # --- USD/BRL ---
        try:
            usd = yf.Ticker("BRL=X")
            hist_usd = usd.history(period="1mo", interval="1d")

            if len(hist_usd) > 0:
                closes_usd = hist_usd["Close"].tolist()
                macro.usd_brl = round(closes_usd[-1], 4)

                if len(closes_usd) >= 6:
                    macro.usd_change_5d = round(
                        ((closes_usd[-1] - closes_usd[-6]) / closes_usd[-6]) * 100, 2
                    )

                # Dollar regime
                if len(closes_usd) >= 10:
                    sma10 = sum(closes_usd[-10:]) / 10
                    if closes_usd[-1] > sma10 * 1.01:
                        macro.usd_regime = "RISING"
                    elif closes_usd[-1] < sma10 * 0.99:
                        macro.usd_regime = "FALLING"
                    else:
                        macro.usd_regime = "STABLE"
        except Exception as e:
            print(f"Erro ao buscar USD/BRL: {e}")

        # Cache result
        _macro_cache[cache_key] = (macro, time.time())
        return macro

    except Exception as e:
        print(f"Erro geral ao buscar dados macro: {e}")
        return None


def get_sector_macro_impact(sector: str, macro_data: MacroData) -> Dict:
    """
    Evaluate the macro impact on the specific sector.

    Commodity sectors are more sensitive to the dollar.
    Financial sectors are more sensitive to Selic/IBOV.
    Consumer sectors are inversely correlated with the dollar.

    Returns:
        Dict with impact_score (-10 to +10), reasons
    """
    from core.constants import SECTOR_CATEGORIES

    category = SECTOR_CATEGORIES.get(sector, "Outros")
    impact = 0
    reasons = []

    ibov_bullish = macro_data.ibov_regime == "BULLISH"
    ibov_bearish = macro_data.ibov_regime == "BEARISH"
    usd_rising = macro_data.usd_regime == "RISING"
    usd_falling = macro_data.usd_regime == "FALLING"

    # All stocks benefit from bullish IBOV
    if ibov_bullish:
        impact += 3
        reasons.append("IBOV em tendencia de alta")
    elif ibov_bearish:
        impact -= 3
        reasons.append("IBOV em tendencia de baixa")

    # Sector impacts
    if category == "Commodities":
        # Exporters benefit from a strong dollar
        if usd_rising:
            impact += 3
            reasons.append("Dolar forte favorece exportadoras")
        elif usd_falling:
            impact -= 2
            reasons.append("Dolar fraco pressiona exportadoras")

    elif category == "Financeiro":
        # Banks correlated with IBOV
        if ibov_bullish:
            impact += 2
            reasons.append("Setor financeiro acompanha IBOV")
        elif ibov_bearish:
            impact -= 2
            reasons.append("Setor financeiro pressionado com IBOV")

    elif category == "Consumo":
        # Consumer sector benefits from a weak dollar (lower inflation)
        if usd_falling:
            impact += 2
            reasons.append("Dolar fraco favorece consumo interno")
        elif usd_rising:
            impact -= 2
            reasons.append("Dolar forte pressiona consumo")

    elif category == "Utilidades":
        # Defensive, less macro impact
        if ibov_bearish:
            impact += 1
            reasons.append("Setor defensivo em mercado de baixa")

    elif category == "Tecnologia":
        if ibov_bullish:
            impact += 2
            reasons.append("Apetite a risco favorece tech")
        elif ibov_bearish:
            impact -= 2
            reasons.append("Aversao a risco pressiona tech")

    # Clamp range
    impact = max(-10, min(10, impact))

    return {
        "sector_category": category,
        "macro_impact_score": impact,
        "reasons": reasons,
    }
