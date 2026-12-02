"""
Divergence Detection - RSI, MACD, OBV
"""

import numpy as np
from typing import Tuple

from indicators.momentum import calculate_rsi_series


def detect_divergence(prices: np.ndarray, indicator: np.ndarray, 
                      lookback: int = 10) -> str:
    """
    Detects divergence between price and an indicator.
    
    Bullish divergence: price makes new lows, indicator makes higher lows
    Bearish divergence: price makes new highs, indicator makes lower highs
    
    Args:
        prices: Array of prices
        indicator: Array of indicator values
        lookback: Analysis period
    
    Returns:
        "BULLISH", "BEARISH", or "NONE"
    """
    if len(prices) < lookback or len(indicator) < lookback:
        return "NONE"
    
    prices_recent = prices[-lookback:]
    indicator_recent = indicator[-lookback:]
    
    # Price trend
    price_trend = prices_recent[-1] - prices_recent[0]
    indicator_trend = indicator_recent[-1] - indicator_recent[0]
    
    # Bearish divergence: price rises, indicator falls
    if price_trend > 0 and indicator_trend < -2:  # Threshold of 2 to avoid noise
        return "BEARISH"
    
    # Bullish divergence: price falls, indicator rises
    if price_trend < 0 and indicator_trend > 2:
        return "BULLISH"
    
    return "NONE"


def detect_rsi_divergence(closes: np.ndarray, period: int = 14, 
                          lookback: int = 15) -> Tuple[str, float]:
    """
    Detects RSI divergence.
    
    Args:
        closes: Array of closing prices
        period: RSI period
        lookback: Divergence analysis period
    
    Returns:
        Tuple (divergence_type, strength)
    """
    if len(closes) < period + lookback:
        return "NONE", 0.0
    
    rsi_series = calculate_rsi_series(closes, period)
    
    # Take the last 'lookback' values
    prices_recent = closes[-lookback:]
    rsi_recent = rsi_series[-lookback:]
    
    # Find local highs and lows
    price_highs_idx = []
    price_lows_idx = []
    
    for i in range(1, len(prices_recent) - 1):
        if prices_recent[i] > prices_recent[i-1] and prices_recent[i] > prices_recent[i+1]:
            price_highs_idx.append(i)
        if prices_recent[i] < prices_recent[i-1] and prices_recent[i] < prices_recent[i+1]:
            price_lows_idx.append(i)
    
    divergence_type = "NONE"
    strength = 0.0
    
    # Bearish divergence: prices making higher tops, RSI making lower tops
    if len(price_highs_idx) >= 2:
        last_high = price_highs_idx[-1]
        prev_high = price_highs_idx[-2]
        
        if (prices_recent[last_high] > prices_recent[prev_high] and 
            rsi_recent[last_high] < rsi_recent[prev_high]):
            divergence_type = "BEARISH"
            strength = rsi_recent[prev_high] - rsi_recent[last_high]
    
    # Bullish divergence: prices making lower bottoms, RSI making higher bottoms
    if len(price_lows_idx) >= 2 and divergence_type == "NONE":
        last_low = price_lows_idx[-1]
        prev_low = price_lows_idx[-2]
        
        if (prices_recent[last_low] < prices_recent[prev_low] and 
            rsi_recent[last_low] > rsi_recent[prev_low]):
            divergence_type = "BULLISH"
            strength = rsi_recent[last_low] - rsi_recent[prev_low]
    
    return divergence_type, abs(strength)


def detect_macd_divergence(closes: np.ndarray, lookback: int = 20) -> Tuple[str, float]:
    """
    Detects MACD divergence.
    
    Args:
        closes: Array of closing prices
        lookback: Analysis period
    
    Returns:
        Tuple (divergence_type, strength)
    """
    if len(closes) < 35 + lookback:
        return "NONE", 0.0
    
    from indicators.trend import calculate_ema_series
    
    # Calculate MACD for the full period
    ema12 = calculate_ema_series(closes, 12)
    ema26 = calculate_ema_series(closes, 26)
    macd = ema12 - ema26
    
    # Take the last 'lookback' values
    prices_recent = closes[-lookback:]
    macd_recent = macd[-lookback:]
    
    # Simple trend analysis
    price_trend = prices_recent[-1] - prices_recent[0]
    macd_trend = macd_recent[-1] - macd_recent[0]
    
    # Normalize to percentage
    price_change_pct = (price_trend / prices_recent[0]) * 100 if prices_recent[0] != 0 else 0
    
    divergence_type = "NONE"
    strength = 0.0
    
    # Bearish divergence
    if price_change_pct > 5 and macd_trend < 0:
        divergence_type = "BEARISH"
        strength = abs(macd_trend)
    
    # Bullish divergence
    elif price_change_pct < -5 and macd_trend > 0:
        divergence_type = "BULLISH"
        strength = abs(macd_trend)
    
    return divergence_type, strength


def detect_obv_divergence(closes: np.ndarray, volumes: np.ndarray, 
                          lookback: int = 10) -> str:
    """
    Detects OBV divergence.
    
    Args:
        closes: Array of closing prices
        volumes: Array of volumes
        lookback: Analysis period
    
    Returns:
        "BULLISH", "BEARISH", or "NONE"
    """
    if len(closes) < lookback:
        return "NONE"
    
    # Calculate OBV
    obv = [0.0]
    for i in range(1, len(closes)):
        if closes[i] > closes[i-1]:
            obv.append(obv[-1] + volumes[i])
        elif closes[i] < closes[i-1]:
            obv.append(obv[-1] - volumes[i])
        else:
            obv.append(obv[-1])
    
    obv_array = np.array(obv)
    
    return detect_divergence(closes[-lookback:], obv_array[-lookback:], lookback)


def get_divergence_score(rsi_div: str, macd_div: str, obv_div: str) -> int:
    """
    Calculates the combined score of the divergences.
    
    Args:
        rsi_div: RSI divergence
        macd_div: MACD divergence
        obv_div: OBV divergence
    
    Returns:
        Score from -30 to +30
    """
    score = 0
    
    div_scores = {
        "BULLISH": 10,
        "BEARISH": -10,
        "NONE": 0,
    }
    
    score += div_scores.get(rsi_div, 0)
    score += div_scores.get(macd_div, 0)
    score += div_scores.get(obv_div, 0)
    
    return score
