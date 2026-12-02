"""
Fundamental Data Service - Fetches data via yfinance

Uses the yfinance library to get fundamental data for B3 stocks:
- Valuation (P/E, P/B, EV/EBITDA, PSR, DY)
- Profitability (ROE, ROA, Margins)
- Indebtedness (Debt/Equity, Liquidity, Total Debt)
- Growth (Revenue Growth, Earnings Growth)
"""

import time
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any

import yfinance as yf

from core.config import get_config


config = get_config()

# In-memory cache for fundamental data (longer duration since it changes infrequently)
_fundamental_cache: Dict[str, tuple] = {}
FUNDAMENTAL_CACHE_DURATION = 3600  # 1 hour


@dataclass
class FundamentalData:
    """Fundamental data of a stock."""
    
    # Identification
    ticker: str
    name: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    
    # Valuation
    pe_ratio: Optional[float] = None           # P/L (trailing)
    forward_pe: Optional[float] = None         # P/L (forward)
    pb_ratio: Optional[float] = None           # P/VP
    ev_ebitda: Optional[float] = None          # EV/EBITDA
    psr: Optional[float] = None                # Price to Sales
    dividend_yield: Optional[float] = None     # DY (percentage, e.g. 8.5 = 8.5%)
    payout_ratio: Optional[float] = None       # Payout (percentage)
    
    # Profitability
    roe: Optional[float] = None                # ROE (percentage)
    roa: Optional[float] = None                # ROA (percentage)
    profit_margin: Optional[float] = None      # Net Margin (percentage)
    operating_margin: Optional[float] = None   # Operating Margin (percentage)
    ebitda_margin: Optional[float] = None      # Margem EBITDA (percentual)
    gross_margin: Optional[float] = None       # Gross Margin (percentage)
    
    # Indebtedness
    debt_to_equity: Optional[float] = None     # Debt/Equity (percentage)
    total_debt: Optional[float] = None         # Total Debt (in millions R$)
    total_cash: Optional[float] = None         # Cash (in millions R$)
    net_debt: Optional[float] = None           # Net Debt (in millions R$)
    current_ratio: Optional[float] = None      # Current Liquidity
    quick_ratio: Optional[float] = None        # Quick Liquidity
    
    # Growth
    revenue_growth: Optional[float] = None     # Revenue Growth YoY (percentage)
    earnings_growth: Optional[float] = None    # Earnings Growth YoY (percentage)
    
    # Meta
    beta: Optional[float] = None
    employees: Optional[int] = None
    book_value: Optional[float] = None         # Book value per share
    market_cap: Optional[float] = None         # Market Cap (in millions R$)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


def _safe_get(info: Dict, key: str, default=None) -> Any:
    """
    Safely access values from the info dictionary.
    Return default if the key does not exist or the value is None/NaN.
    """
    value = info.get(key)
    if value is None:
        return default
    # Check whether it is NaN
    try:
        import math
        if isinstance(value, float) and math.isnan(value):
            return default
    except (TypeError, ValueError):
        pass
    return value


def _to_percentage(value: Optional[float]) -> Optional[float]:
    """
    Convert decimal to percentage.
    Ex: 0.15 -> 15.0
    """
    if value is None:
        return None
    return round(value * 100, 2)


def _to_millions(value: Optional[float]) -> Optional[float]:
    """
    Convert value to millions.
    Ex: 50000000000 -> 50000
    """
    if value is None:
        return None
    return round(value / 1_000_000, 2)


def get_fundamental_data_yfinance(ticker: str) -> Optional[FundamentalData]:
    """
    Fetch fundamental data via yfinance.
    
    Args:
        ticker: Stock ticker (e.g. PETR4)
    
    Returns:
        FundamentalData or None if it fails
    """
    yahoo_symbol = f"{ticker.upper()}.SA"
    
    try:
        stock = yf.Ticker(yahoo_symbol)
        info = stock.info
        
        if not info or info.get("regularMarketPrice") is None:
            print(f"⚠️ Nenhum dado encontrado para {ticker}")
            return None
        
        # Calculate net debt
        total_debt = _safe_get(info, "totalDebt")
        total_cash = _safe_get(info, "totalCash")
        net_debt = None
        if total_debt is not None and total_cash is not None:
            net_debt = total_debt - total_cash
        
        return FundamentalData(
            ticker=ticker.upper(),
            name=_safe_get(info, "shortName") or _safe_get(info, "longName") or ticker.upper(),
            sector=_safe_get(info, "sector"),
            industry=_safe_get(info, "industry"),
            
            # Valuation
            pe_ratio=_safe_get(info, "trailingPE"),
            forward_pe=_safe_get(info, "forwardPE"),
            pb_ratio=_safe_get(info, "priceToBook"),
            ev_ebitda=_safe_get(info, "enterpriseToEbitda"),
            psr=_safe_get(info, "priceToSalesTrailing12Months"),
            dividend_yield=_safe_get(info, "dividendYield"),
            payout_ratio=_to_percentage(_safe_get(info, "payoutRatio")),
            
            # Profitability
            roe=_to_percentage(_safe_get(info, "returnOnEquity")),
            roa=_to_percentage(_safe_get(info, "returnOnAssets")),
            profit_margin=_to_percentage(_safe_get(info, "profitMargins")),
            operating_margin=_to_percentage(_safe_get(info, "operatingMargins")),
            ebitda_margin=_to_percentage(_safe_get(info, "ebitdaMargins")),
            gross_margin=_to_percentage(_safe_get(info, "grossMargins")),
            
            # Indebtedness
            debt_to_equity=_safe_get(info, "debtToEquity"),
            total_debt=_to_millions(total_debt),
            total_cash=_to_millions(total_cash),
            net_debt=_to_millions(net_debt),
            current_ratio=_safe_get(info, "currentRatio"),
            quick_ratio=_safe_get(info, "quickRatio"),
            
            # Growth
            revenue_growth=_to_percentage(_safe_get(info, "revenueGrowth")),
            earnings_growth=_to_percentage(_safe_get(info, "earningsGrowth")),
            
            # Meta
            beta=_safe_get(info, "beta"),
            employees=_safe_get(info, "fullTimeEmployees"),
            book_value=_safe_get(info, "bookValue"),
            market_cap=_to_millions(_safe_get(info, "marketCap")),
        )
        
    except Exception as e:
        print(f"⚠️ Erro ao buscar dados fundamentalistas de {ticker}: {e}")
        return None


def get_fundamental_data(ticker: str, use_cache: bool = True) -> Optional[FundamentalData]:
    """
    Fetch fundamental data for a stock.
    
    Args:
        ticker: Stock ticker (e.g. PETR4)
        use_cache: Whether to use the cache (default: True)
    
    Returns:
        FundamentalData or None if it fails
    """
    ticker = ticker.upper()
    
    # Remove F suffix from fractional stocks
    if ticker.endswith('F') and len(ticker) >= 5:
        ticker = ticker[:-1]
    
    cache_key = f"fundamental_{ticker}"
    
    # Check cache
    if use_cache and cache_key in _fundamental_cache:
        cached_data, timestamp = _fundamental_cache[cache_key]
        if time.time() - timestamp < FUNDAMENTAL_CACHE_DURATION:
            return cached_data
    
    # Fetch data via yfinance
    data = get_fundamental_data_yfinance(ticker)
    
    # Save to cache even if None (avoids repeated requests)
    if data:
        _fundamental_cache[cache_key] = (data, time.time())
    
    return data


def clear_fundamental_cache():
    """Clear the fundamental data cache."""
    global _fundamental_cache
    _fundamental_cache = {}
