"""
Data Service - Fetches stock data via Yahoo Finance and Brapi

Priority: Yahoo Finance first, Brapi as fallback.
Checks data freshness before accepting it.
- If the last candle is more than MAX_DATA_AGE_DAYS days old, tries an alternative source
"""

import time
from datetime import datetime
import requests
from typing import Dict, List, Optional, Literal
from dataclasses import dataclass

from core.config import get_config
from core.constants import STOCK_SECTORS


config = get_config()

# In-memory cache
_cache: Dict[str, tuple] = {}

# Maximum acceptable data "age" in days
# If the last candle is older than this, try another source
MAX_DATA_AGE_DAYS = 3

# Supported interval configuration
# interval -> automatic range and minimum required candles
# Note: For intraday intervals, Brapi may limit the amount of data
# depending on the plan.
INTERVAL_CONFIG = {
    "15m": {"range": "1mo", "min_candles": 50, "yahoo_range_days": 30},
    "1h": {"range": "3mo", "min_candles": 50, "yahoo_range_days": 90},
    "1d": {"range": "6mo", "min_candles": 50, "yahoo_range_days": 180},
}

# Supported interval types
TimeframeInterval = Literal["15m", "1h", "1d"]

# Default interval
DEFAULT_INTERVAL: TimeframeInterval = "1d"

# Minimum candles required for analysis
MIN_CANDLES_FOR_ANALYSIS = 50


def filter_valid_candles(history: List[Dict], debug: bool = False) -> List[Dict]:
    """
    Filter invalid candles (with None values in essential fields).
    
    Brapi may return candles with all values None for times
    outside trading hours or on holidays. This causes calculation errors in numpy.
    
    Args:
        history: List of candles from the history
        debug: If True, prints debug information
    
    Returns:
        Filtered list containing only valid candles
    """
    if not history:
        return []
    
    valid_candles = []
    invalid_count = 0
    
    for candle in history:
        # A candle is valid if it has a non-null close
        # (close is the most important field for the calculations)
        close_value = candle.get("close")
        if close_value is not None:
            valid_candles.append(candle)
        else:
            invalid_count += 1
            if debug:
                print(f"  ⚠️ Candle inválido filtrado: {candle.get('date')}")
    
    if invalid_count > 0:
        print(f"  📊 Filtragem: {invalid_count} candles inválidos removidos de {len(history)} total")
    
    return valid_candles


def is_data_fresh(data: Optional[Dict], max_age_days: int = MAX_DATA_AGE_DAYS) -> bool:
    """
    Check whether the historical data is up to date.
    
    Args:
        data: Dict with stock data (including 'history')
        max_age_days: Maximum number of days the data may be old
    
    Returns:
        True if the data is fresh, False if it is outdated
    """
    if not data:
        return False
    
    history = data.get("history", [])
    if not history:
        return False
    
    last_candle = history[-1]
    last_date = last_candle.get("date")
    
    if last_date is None:
        return False
    
    try:
        # Convert timestamp to datetime
        if isinstance(last_date, int):
            last_dt = datetime.fromtimestamp(last_date)
        elif isinstance(last_date, str):
            # Try to parse date string
            try:
                last_dt = datetime.fromisoformat(last_date.replace("Z", "+00:00"))
            except Exception:
                last_dt = datetime.strptime(last_date[:10], "%Y-%m-%d")
        else:
            return True  # Cannot verify, assume it is ok
        
        # Calculate data age
        now = datetime.now()
        age_days = (now - last_dt).days
        
        # Account for weekends (if today is Monday, Friday data is ok)
        weekday = now.weekday()
        if weekday == 0:  # Monday
            max_age_days += 2  # Allow Friday
        elif weekday == 5:  # Saturday
            max_age_days += 1  # Allow Friday
        elif weekday == 6:  # Sunday
            max_age_days += 2  # Allow Friday
        
        return age_days <= max_age_days
        
    except Exception:
        return True  # On error, assume it is ok


def is_fractional_stock(symbol: str) -> bool:
    """
    Check whether a stock is fractional (ends in 'F').
    
    Examples:
        PETR4F -> True (fractional)
        PETR4 -> False (round lot)
        VALE3F -> True (fractional)
    """
    return symbol.upper().endswith('F') and len(symbol) >= 5


def get_base_symbol(symbol: str) -> str:
    """
    Return the base symbol of a fractional stock.
    
    Examples:
        RAIZ4F -> RAIZ4
        PETR4F -> PETR4
        VALE3 -> VALE3 (already base)
    """
    if is_fractional_stock(symbol):
        return symbol[:-1].upper()
    return symbol.upper()


@dataclass
class DataService:
    """Service for fetching stock data."""
    
    api_key: str = ""
    timeout: int = 15
    
    def __post_init__(self):
        if not self.api_key:
            self.api_key = config.brapi_api_key


def get_stock_data_brapi(
    symbol: str,
    interval: str = DEFAULT_INTERVAL,
    api_key: str = ""
) -> Optional[Dict]:
    """
    Fetch historical data for a stock via Brapi.dev.
    
    Args:
        symbol: Stock ticker (e.g. PETR4)
        interval: Time interval (15m, 1h, 1d)
        api_key: API key
    
    Returns:
        Dict with data or None if it fails
    """
    if not api_key:
        api_key = config.brapi_api_key
    
    # Get interval configuration (uses default if invalid)
    interval_config = INTERVAL_CONFIG.get(interval, INTERVAL_CONFIG[DEFAULT_INTERVAL])
    
    try:
        url = f"https://brapi.dev/api/quote/{symbol}"
        params = {
            "range": interval_config["range"],
            "interval": interval,
            "token": api_key
        }
        
        response = requests.get(url, params=params, timeout=config.api_timeout)
        
        if response.status_code == 200:
            data = response.json()
            if "results" in data and len(data["results"]) > 0:
                result = data["results"][0]
                
                if "historicalDataPrice" in result and result["historicalDataPrice"]:
                    # Filter invalid candles (with None values)
                    filtered_history = filter_valid_candles(result["historicalDataPrice"])
                    
                    if filtered_history:
                        return {
                            "symbol": symbol,
                            "name": result.get("longName", symbol),
                            "current_price": result.get("regularMarketPrice", 0),
                            "change": result.get("regularMarketChange", 0),
                            "change_percent": result.get("regularMarketChangePercent", 0),
                            "volume": result.get("regularMarketVolume", 0),
                            "history": filtered_history,
                            "interval": interval,
                            "range": interval_config["range"]
                        }
        return None
    except Exception:
        return None


def get_stock_data_yahoo(
    symbol: str,
    interval: str = DEFAULT_INTERVAL
) -> Optional[Dict]:
    """
    Fetch historical data via Yahoo Finance (fallback).
    
    Args:
        symbol: Stock ticker (e.g., PETR4)
        interval: Time interval (15m, 1h, 1d)
    
    Returns:
        Dict with data or None if failed
    """
    try:
        yahoo_symbol = f"{symbol}.SA"
        
        # Get interval config (use default if invalid)
        interval_config = INTERVAL_CONFIG.get(interval, INTERVAL_CONFIG[DEFAULT_INTERVAL])
        
        end_time = int(time.time())
        range_days = interval_config["yahoo_range_days"]
        start_time = end_time - (range_days * 24 * 60 * 60)
        
        # Map interval to Yahoo format
        yahoo_interval = interval if interval in ["15m", "1h", "1d"] else "1d"
        
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{yahoo_symbol}"
        params = {
            "period1": start_time,
            "period2": end_time,
            "interval": yahoo_interval
        }
        headers = {"User-Agent": "Mozilla/5.0"}
        
        response = requests.get(url, params=params, headers=headers,
                                timeout=config.api_timeout)
        
        if response.status_code == 200:
            data = response.json()
            chart = data.get("chart", {}).get("result", [])
            
            if chart and len(chart) > 0:
                result = chart[0]
                quotes = result.get("indicators", {}).get("quote", [{}])[0]
                timestamps = result.get("timestamp", [])
                
                if timestamps and quotes:
                    history = []
                    closes = quotes.get("close", [])
                    opens = quotes.get("open", [])
                    highs = quotes.get("high", [])
                    lows = quotes.get("low", [])
                    volumes = quotes.get("volume", [])
                    
                    for i, ts in enumerate(timestamps):
                        if i < len(closes) and closes[i] is not None:
                            history.append({
                                "date": ts,
                                "open": opens[i] if i < len(opens) and opens[i] else closes[i],
                                "close": closes[i],
                                "high": highs[i] if i < len(highs) and highs[i] else closes[i],
                                "low": lows[i] if i < len(lows) and lows[i] else closes[i],
                                "volume": volumes[i] if i < len(volumes) and volumes[i] else 0
                            })
                    
                    if history:
                        meta = result.get("meta", {})
                        current_price = meta.get("regularMarketPrice", history[-1]["close"])
                        # IMPORTANT: Use regularMarketPreviousClose or previousClose
                        # DO NOT use chartPreviousClose (it is the price at the start of the range, not the previous day)
                        prev_close = meta.get("regularMarketPreviousClose") or meta.get("previousClose")
                        if not prev_close:
                            # Fallback: use second-to-last candle if available
                            prev_close = history[-2]["close"] if len(history) >= 2 else current_price
                        change = current_price - prev_close
                        change_pct = (change / prev_close * 100) if prev_close else 0
                        
                        return {
                            "symbol": symbol,
                            "name": meta.get("longName", symbol),
                            "current_price": current_price,
                            "change": change,
                            "change_percent": change_pct,
                            "volume": meta.get("regularMarketVolume", 0),
                            "history": history,
                            "interval": interval,
                            "range": interval_config["range"]
                        }
        return None
    except Exception:
        return None


def get_stock_data(
    symbol: str,
    interval: str = DEFAULT_INTERVAL
) -> Optional[Dict]:
    """
    Fetch historical data for a stock (Yahoo first, Brapi fallback).

    Checks data freshness and uses Brapi if Yahoo is unavailable.

    Handles fractional stocks (ending in 'F') by fetching historical data
    from the base symbol but maintaining the original symbol in the response.

    Args:
        symbol: Stock ticker (e.g., PETR4, RAIZ4F)
        interval: Time interval (15m, 1h, 1d)

    Returns:
        Dict with data or None
    """
    original_symbol = symbol.upper()

    # Try Yahoo first
    yahoo_data = get_stock_data_yahoo(original_symbol, interval)

    # Check if Yahoo data is valid AND fresh
    yahoo_valid = (
        yahoo_data and
        len(yahoo_data.get("history", [])) >= MIN_CANDLES_FOR_ANALYSIS and
        is_data_fresh(yahoo_data)
    )

    if yahoo_valid:
        yahoo_data["data_source"] = "yahoo"
        return yahoo_data

    # Yahoo failed or data is stale - try Brapi
    print(f"⚠️ {original_symbol}: Dados Yahoo ausentes ou desatualizados, tentando Brapi...")
    time.sleep(0.3)
    brapi_data = get_stock_data_brapi(original_symbol, interval)

    # Check if Brapi data is valid AND fresh
    brapi_valid = (
        brapi_data and
        len(brapi_data.get("history", [])) >= MIN_CANDLES_FOR_ANALYSIS and
        is_data_fresh(brapi_data)
    )

    if brapi_valid:
        brapi_data["data_source"] = "brapi"
        print(f"✅ {original_symbol}: Usando dados da Brapi")
        return brapi_data

    # If it's a fractional stock, try base symbol
    if is_fractional_stock(original_symbol):
        base_symbol = get_base_symbol(original_symbol)
        print(f"Ação fracionada detectada: {original_symbol} -> buscando histórico de {base_symbol}")

        # Try base symbol on Yahoo first
        time.sleep(0.3)
        base_data = get_stock_data_yahoo(base_symbol, interval)

        if base_data and len(base_data.get("history", [])) >= MIN_CANDLES_FOR_ANALYSIS:
            base_data["symbol"] = original_symbol
            base_data["base_symbol"] = base_symbol
            base_data["is_fractional"] = True
            base_data["fractional_note"] = f"Histórico obtido do lote padrão ({base_symbol})"
            base_data["data_source"] = "yahoo"
            return base_data

        # Try base symbol on Brapi as last resort
        base_data = get_stock_data_brapi(base_symbol, interval)

        if base_data and len(base_data.get("history", [])) >= MIN_CANDLES_FOR_ANALYSIS:
            base_data["symbol"] = original_symbol
            base_data["base_symbol"] = base_symbol
            base_data["is_fractional"] = True
            base_data["fractional_note"] = f"Histórico obtido do lote padrão ({base_symbol})"
            base_data["data_source"] = "brapi"
            return base_data

    # Return whatever we have (Yahoo data even if stale, or None)
    if yahoo_data and len(yahoo_data.get("history", [])) >= MIN_CANDLES_FOR_ANALYSIS:
        yahoo_data["data_source"] = "yahoo"
        yahoo_data["data_stale"] = True
        print(f"⚠️ {original_symbol}: Usando dados Yahoo (possivelmente desatualizados)")
        return yahoo_data

    return brapi_data or yahoo_data


def get_stock_basic_brapi(symbol: str) -> Optional[Dict]:
    """
    Fetch basic data for a stock via Brapi (no history).
    
    Args:
        symbol: Stock ticker
    
    Returns:
        Dict with basic data
    """
    try:
        url = f"https://brapi.dev/api/quote/{symbol}"
        params = {"token": config.brapi_api_key}
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if "results" in data and len(data["results"]) > 0:
                result = data["results"][0]
                return {
                    "ticker": symbol,
                    "name": result.get("longName", symbol),
                    "price": result.get("regularMarketPrice", 0),
                    "change": result.get("regularMarketChange", 0),
                    "changePercent": result.get("regularMarketChangePercent", 0),
                    "sector": STOCK_SECTORS.get(symbol, "Outros"),
                    "volume": result.get("regularMarketVolume", 0),
                }
        return None
    except Exception:
        return None


def get_stock_basic_yahoo(symbol: str) -> Optional[Dict]:
    """
    Fetch basic data via Yahoo Finance (no history).
    
    Args:
        symbol: Stock ticker
    
    Returns:
        Dict with basic data
    """
    try:
        yahoo_symbol = f"{symbol}.SA"
        
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{yahoo_symbol}"
        params = {"interval": "1d", "range": "1d"}
        headers = {"User-Agent": "Mozilla/5.0"}
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            chart = data.get("chart", {}).get("result", [])
            
            if chart and len(chart) > 0:
                meta = chart[0].get("meta", {})
                current_price = meta.get("regularMarketPrice", 0)
                # IMPORTANT: Use regularMarketPreviousClose or previousClose
                # DO NOT use chartPreviousClose (it is the price at the start of the range, not the previous day)
                previous_close = meta.get("regularMarketPreviousClose") or meta.get("previousClose")
                if not previous_close:
                    previous_close = current_price  # Fallback to avoid division by zero
                change = current_price - previous_close
                change_pct = (change / previous_close * 100) if previous_close else 0
                
                return {
                    "ticker": symbol,
                    "name": meta.get("shortName", symbol),
                    "price": current_price,
                    "change": round(change, 2),
                    "changePercent": round(change_pct, 2),
                    "sector": STOCK_SECTORS.get(symbol, "Outros"),
                    "volume": meta.get("regularMarketVolume", 0),
                }
        return None
    except Exception:
        return None


def get_stock_basic(symbol: str) -> Optional[Dict]:
    """
    Fetch basic data for a stock (fast, no indicators).
    
    Args:
        symbol: Stock ticker
    
    Returns:
        Dict with basic data
    """
    # Check cache
    cache_key = f"basic_{symbol}"
    if cache_key in _cache:
        cached_data, timestamp = _cache[cache_key]
        if time.time() - timestamp < config.cache_duration:
            return cached_data
    
    # Fetch data (Yahoo first, Brapi fallback)
    data = get_stock_basic_yahoo(symbol)
    if not data:
        data = get_stock_basic_brapi(symbol)
    
    # Save to cache
    if data:
        _cache[cache_key] = (data, time.time())
    
    return data


def get_available_stocks_brapi(
    search: Optional[str] = None,
    sort_by: str = "volume",
    sort_order: str = "desc",
    limit: int = 50,
    page: int = 1,
    stock_type: str = "stock"
) -> List[Dict]:
    """
    Fetch the list of stocks available on Brapi.

    Args:
        search: Search term (ticker or name)
        sort_by: Field to sort by (volume, close, change, name)
        sort_order: Sort direction (asc, desc)
        limit: Result limit
        page: Result page (1-indexed)
        stock_type: Asset type (stock, fund, bdr)

    Returns:
        List of available stocks
    """
    cache_key = f"available_stocks_{search or 'all'}_{sort_by}_{sort_order}_{limit}_p{page}_{stock_type}"
    
    # Check cache
    if cache_key in _cache:
        cached_data, timestamp = _cache[cache_key]
        if time.time() - timestamp < config.cache_duration:
            return cached_data
    
    try:
        url = "https://brapi.dev/api/quote/list"
        params = {
            "token": config.brapi_api_key,
            "sortBy": sort_by,
            "sortOrder": sort_order,
            "limit": limit,
            "page": page,
            "type": stock_type,
        }
        
        if search:
            params["search"] = search
        
        response = requests.get(url, params=params, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            stocks = data.get("stocks", [])
            
            # Format result
            result = []
            for stock in stocks:
                ticker = stock.get("stock", "")
                close_price = stock.get("close", 0)
                change_pct = stock.get("change", 0)  # Brapi returns % in the "change" field
                # Calculate the absolute change value from the %
                change_value = (close_price * change_pct / 100) if close_price and change_pct else 0
                
                result.append({
                    "ticker": ticker,
                    "name": stock.get("name", ticker),
                    "price": close_price,
                    "change": round(change_value, 2),
                    "changePercent": change_pct,
                    "sector": stock.get("sector", STOCK_SECTORS.get(ticker, "Outros")),
                    "volume": stock.get("volume", 0),
                    "marketCap": stock.get("market_cap", 0),
                    "logo": stock.get("logo", ""),
                })
            
            # Save to cache
            _cache[cache_key] = (result, time.time())
            return result
        
        return []
    except Exception as e:
        print(f"Erro ao buscar ações disponíveis: {e}")
        return []


def _get_all_stocks_cached() -> List[Dict]:
    """
    Fetch all stocks from Brapi via pagination and cache them.
    Used internally for efficient pagination.
    """
    cache_key = "all_stocks_by_volume"
    if cache_key in _cache:
        cached_data, timestamp = _cache[cache_key]
        if time.time() - timestamp < config.cache_duration:
            return cached_data

    all_stocks = []
    page = 1
    page_size = 250

    while True:
        batch = get_available_stocks_brapi(
            sort_by="volume",
            sort_order="desc",
            limit=page_size,
            page=page,
            stock_type="stock"
        )
        if not batch:
            break
        all_stocks.extend(batch)
        if len(batch) < page_size:
            break  # last page
        page += 1

    _cache[cache_key] = (all_stocks, time.time())
    return all_stocks


def get_top_stocks_by_volume(limit: int = 10, offset: int = 0) -> tuple:
    """
    Return the top assets by trading volume with pagination.

    Args:
        limit: Number of assets to return
        offset: Starting position in the list

    Returns:
        Tuple (stocks_page, total_count)
    """
    all_stocks = _get_all_stocks_cached()
    total = len(all_stocks)
    page = all_stocks[offset:offset + limit]
    return page, total


def search_stocks(query: str, limit: int = 20, offset: int = 0) -> tuple:
    """
    Search stocks by ticker or name with pagination.
    Filters locally from the full cache, with fallback to Brapi.

    Args:
        query: Search term
        limit: Result limit
        offset: Starting position in the list

    Returns:
        Tuple (stocks_page, total_count)
    """
    all_stocks = _get_all_stocks_cached()
    query_upper = query.upper().strip()

    if all_stocks:
        filtered = [
            s for s in all_stocks
            if query_upper in s.get("ticker", "").upper()
            or query_upper in s.get("name", "").upper()
        ]
    else:
        # Fallback: fetch directly from Brapi if cache is empty
        filtered = get_available_stocks_brapi(
            search=query,
            sort_by="volume",
            sort_order="desc",
            limit=200,
            stock_type="stock"
        )

    total = len(filtered)
    page = filtered[offset:offset + limit]
    return page, total


def get_all_stocks_basic(
    symbols: Optional[List[str]] = None,
    search: Optional[str] = None,
    limit: int = 25,
    offset: int = 0
) -> tuple:
    """
    Fetch basic stock data with pagination.

    If symbols are provided, fetch data for those specific stocks.
    If search is provided, fetch stocks matching the term.
    If none is provided, return the top assets by volume.

    Args:
        symbols: List of specific symbols
        search: Search term
        limit: Result limit
        offset: Starting position in the list

    Returns:
        Tuple (stocks, total_count)
    """
    # If there is a list of symbols, fetch each one (without pagination)
    if symbols:
        cache_key = f"stocks_basic_{'_'.join(sorted(symbols))}"
        if cache_key in _cache:
            cached_data, timestamp = _cache[cache_key]
            if time.time() - timestamp < config.cache_duration:
                return cached_data, len(cached_data)

        stocks = []
        for symbol in symbols:
            try:
                basic = get_stock_basic(symbol)
                if basic:
                    stocks.append(basic)
                else:
                    stocks.append({
                        "ticker": symbol,
                        "name": symbol,
                        "price": 0,
                        "change": 0,
                        "changePercent": 0,
                        "sector": STOCK_SECTORS.get(symbol, "Outros"),
                        "volume": 0,
                    })
            except Exception:
                continue

        _cache[cache_key] = (stocks, time.time())
        return stocks, len(stocks)

    if search:
        return search_stocks(search, limit, offset)

    return get_top_stocks_by_volume(limit, offset)


def clear_cache():
    """Limpa o cache."""
    global _cache
    _cache = {}

