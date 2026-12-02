"""
Volatility Indicators - ATR, Bollinger Bands
"""

import numpy as np
from typing import Tuple


def calculate_atr(highs: np.ndarray, lows: np.ndarray, closes: np.ndarray, 
                  period: int = 14) -> float:
    """
    Calculates ATR (Average True Range).
    
    Measures the average volatility of the asset.
    
    Args:
        highs: Array of highs
        lows: Array of lows
        closes: Array of closing prices
        period: Period (default: 14)
    
    Returns:
        ATR value
    """
    if len(closes) < period + 1:
        return float(np.mean(highs - lows)) if len(highs) > 0 else 1.0
    
    tr_list = []
    for i in range(1, len(closes)):
        tr = max(
            highs[i] - lows[i],
            abs(highs[i] - closes[i-1]),
            abs(lows[i] - closes[i-1])
        )
        tr_list.append(tr)
    
    # Wilder's smoothing for ATR
    if len(tr_list) < period:
        return float(np.mean(tr_list)) if tr_list else 1.0
    
    atr = np.mean(tr_list[:period])
    for i in range(period, len(tr_list)):
        atr = (atr * (period - 1) + tr_list[i]) / period
    
    return float(atr)


def calculate_bollinger(closes: np.ndarray, period: int = 20, 
                        std_dev: float = 2.0) -> Tuple[float, float, float, float]:
    """
    Calculates Bollinger Bands.
    
    Args:
        closes: Array of closing prices
        period: Average period (default: 20)
        std_dev: Number of standard deviations (default: 2.0)
    
    Returns:
        Tuple (upper, middle, lower, width)
    
    Interpretation:
        Price > Upper: Overbought
        Price < Lower: Oversold
        Narrow width: Possible breakout
    """
    if len(closes) < period:
        price = closes[-1] if len(closes) > 0 else 0
        return price, price, price, 0.0
    
    sma = float(np.mean(closes[-period:]))
    std = float(np.std(closes[-period:]))
    
    upper = sma + (std * std_dev)
    lower = sma - (std * std_dev)
    width = ((upper - lower) / sma) * 100 if sma > 0 else 0
    
    return upper, sma, lower, width


def calculate_volatility(closes: np.ndarray, period: int = 20) -> float:
    """
    Calculates historical volatility (standard deviation of returns).
    
    Args:
        closes: Array of closing prices
        period: Period (default: 20)
    
    Returns:
        Volatility as a percentage
    """
    if len(closes) < period + 1:
        return 2.0  # Default value
    
    returns = np.diff(closes[-period-1:]) / closes[-period-1:-1] * 100
    volatility = float(np.std(returns))
    
    return volatility


def analyze_volatility(atr: float, bb_width: float, volatility: float,
                       current_price: float, bb_upper: float, bb_lower: float) -> dict:
    """
    Analyzes volatility conditions.
    
    Args:
        atr: Average True Range
        bb_width: Width of the Bollinger Bands
        volatility: Volatility of returns
        current_price: Current price
        bb_upper, bb_lower: Bollinger Bands
    
    Returns:
        Dict with volatility analysis
    """
    # Position within the bands (0-100%)
    bb_position = ((current_price - bb_lower) / (bb_upper - bb_lower) * 100 
                   if bb_upper != bb_lower else 50)
    
    # Volatility classification
    if volatility < 1.5:
        vol_level = "BAIXA"
        vol_score = 1
    elif volatility < 2.5:
        vol_level = "NORMAL"
        vol_score = 2
    elif volatility < 4:
        vol_level = "ALTA"
        vol_score = 3
    else:
        vol_level = "MUITO_ALTA"
        vol_score = 4
    
    # Squeeze detection (narrow BB)
    squeeze = bb_width < 10
    
    # Potential breakout
    near_upper = bb_position > 90
    near_lower = bb_position < 10
    outside_bands = current_price > bb_upper or current_price < bb_lower
    
    return {
        "volatility_level": vol_level,
        "volatility_score": vol_score,
        "volatility_pct": round(volatility, 2),
        "bb_position": round(bb_position, 1),
        "squeeze": squeeze,
        "near_upper_band": near_upper,
        "near_lower_band": near_lower,
        "outside_bands": outside_bands,
        "atr": round(atr, 2),
        "bb_width": round(bb_width, 2),
    }
