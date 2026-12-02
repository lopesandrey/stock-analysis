"""
Momentum Indicators - RSI, Stochastic, MFI
"""

import numpy as np
from typing import Tuple


def calculate_rsi(closes: np.ndarray, period: int = 14) -> float:
    """
    Calculates RSI (Relative Strength Index) using Wilder's method.
    
    Args:
        closes: Array of closing prices
        period: RSI period (default: 14)
    
    Returns:
        RSI value (0-100)
    
    Interpretation:
        RSI > 70: Overbought
        RSI < 30: Oversold
        RSI 40-60: Neutral zone
    """
    if len(closes) < period + 1:
        return 50.0
    
    deltas = np.diff(closes)
    gains = np.where(deltas > 0, deltas, 0)
    losses = np.where(deltas < 0, -deltas, 0)
    
    # Wilder's smoothing
    avg_gain = np.mean(gains[:period])
    avg_loss = np.mean(losses[:period])
    
    for i in range(period, len(gains)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
    
    if avg_loss == 0:
        return 100.0
    
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    
    return float(rsi)


def calculate_rsi_series(closes: np.ndarray, period: int = 14) -> np.ndarray:
    """
    Calculates the full RSI series for divergence detection.
    
    Args:
        closes: Array of closing prices
        period: RSI period
    
    Returns:
        Array of RSI values
    """
    if len(closes) < period + 1:
        return np.full(len(closes), 50.0)
    
    rsi_series = np.full(len(closes), 50.0)
    
    deltas = np.diff(closes)
    gains = np.where(deltas > 0, deltas, 0)
    losses = np.where(deltas < 0, -deltas, 0)
    
    avg_gain = np.mean(gains[:period])
    avg_loss = np.mean(losses[:period])
    
    for i in range(period, len(deltas)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
        
        if avg_loss == 0:
            rsi_series[i + 1] = 100.0
        else:
            rs = avg_gain / avg_loss
            rsi_series[i + 1] = 100 - (100 / (1 + rs))
    
    return rsi_series


def calculate_stochastic(closes: np.ndarray, highs: np.ndarray, lows: np.ndarray, 
                         k_period: int = 14, d_period: int = 3) -> Tuple[float, float]:
    """
    Correctly calculates Stochastic %K and %D.
    
    %K = (Close - Lowest Low) / (Highest High - Lowest Low) * 100
    %D = 3-period SMA of %K
    
    Args:
        closes: Array of closing prices
        highs: Array of highs
        lows: Array of lows
        k_period: %K period (default: 14)
        d_period: %D period (default: 3)
    
    Returns:
        Tuple (K, D)
    
    Interpretation:
        K > 80: Overbought
        K < 20: Oversold
        K/D crossover: Reversal signal
    """
    if len(closes) < k_period + d_period:
        return 50.0, 50.0
    
    # Calculate %K for the last d_period days in order to calculate %D
    k_values = []
    
    for i in range(d_period):
        idx_end = len(closes) - i
        idx_start = idx_end - k_period
        
        if idx_start < 0:
            continue
            
        period_highs = highs[idx_start:idx_end]
        period_lows = lows[idx_start:idx_end]
        period_close = closes[idx_end - 1]
        
        lowest_low = np.min(period_lows)
        highest_high = np.max(period_highs)
        
        if highest_high == lowest_low:
            k_values.append(50.0)
        else:
            k = ((period_close - lowest_low) / (highest_high - lowest_low)) * 100
            k_values.append(k)
    
    k_values.reverse()  # Chronological order
    
    k = k_values[-1] if k_values else 50.0
    d = float(np.mean(k_values)) if k_values else 50.0
    
    return float(k), float(d)


def calculate_mfi(highs: np.ndarray, lows: np.ndarray, closes: np.ndarray, 
                  volumes: np.ndarray, period: int = 14) -> float:
    """
    Calculates the Money Flow Index (RSI with volume).
    
    MFI is more reliable than pure RSI because it considers volume.
    
    Args:
        highs: Array of highs
        lows: Array of lows
        closes: Array of closing prices
        volumes: Array of volumes
        period: Period (default: 14)
    
    Returns:
        MFI value (0-100)
    
    Interpretation:
        MFI > 80: Overbought
        MFI < 20: Oversold
    """
    if len(closes) < period + 1:
        return 50.0
    
    typical_prices = (highs + lows + closes) / 3
    money_flow = typical_prices * volumes
    
    positive_flow = 0.0
    negative_flow = 0.0
    
    for i in range(1, period + 1):
        idx = -(period + 1 - i)
        idx_prev = idx - 1
        
        if typical_prices[idx] > typical_prices[idx_prev]:
            positive_flow += money_flow[idx]
        elif typical_prices[idx] < typical_prices[idx_prev]:
            negative_flow += money_flow[idx]
    
    if negative_flow == 0:
        return 100.0 if positive_flow > 0 else 50.0
    
    money_ratio = positive_flow / negative_flow
    mfi = 100 - (100 / (1 + money_ratio))
    
    return float(mfi)


