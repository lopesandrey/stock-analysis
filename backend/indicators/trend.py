"""
Trend Indicators - Moving Averages, MACD, ADX
"""

import numpy as np
from typing import List, Tuple


def calculate_sma(prices: np.ndarray, period: int) -> float:
    """
    Calculates SMA (Simple Moving Average).
    
    Args:
        prices: Array of prices
        period: Average period
    
    Returns:
        SMA value
    """
    if len(prices) < period:
        return float(np.mean(prices)) if len(prices) > 0 else 0.0
    
    return float(np.mean(prices[-period:]))


def calculate_ema(prices: np.ndarray, period: int) -> float:
    """
    Calculates EMA (Exponential Moving Average).
    
    Args:
        prices: Array of prices
        period: EMA period
    
    Returns:
        EMA value
    """
    if len(prices) < period:
        return float(np.mean(prices)) if len(prices) > 0 else 0.0
    
    multiplier = 2 / (period + 1)
    ema = np.mean(prices[:period])  # First value is the SMA
    
    for price in prices[period:]:
        ema = (price * multiplier) + (ema * (1 - multiplier))
    
    return float(ema)


def calculate_ema_series(prices: np.ndarray, period: int) -> np.ndarray:
    """
    Calculates the full EMA series.
    
    Args:
        prices: Array of prices
        period: EMA period
    
    Returns:
        Array with EMA values
    """
    if len(prices) < period:
        return prices.copy()
    
    ema_series = np.zeros(len(prices))
    multiplier = 2 / (period + 1)
    
    # First value is the SMA
    ema_series[period - 1] = np.mean(prices[:period])
    
    for i in range(period, len(prices)):
        ema_series[i] = (prices[i] * multiplier) + (ema_series[i-1] * (1 - multiplier))
    
    return ema_series


def calculate_macd(closes: np.ndarray) -> Tuple[float, float, float]:
    """
    Correctly calculates MACD, Signal and Histogram.
    
    MACD = EMA12 - EMA26
    Signal = EMA9 of the MACD
    Histogram = MACD - Signal
    
    Args:
        closes: Array of closing prices
    
    Returns:
        Tuple (macd_line, signal_line, histogram)
    
    Interpretation:
        MACD > Signal: Bullish momentum
        MACD < Signal: Bearish momentum
        Histogram growing: Momentum strengthening
    """
    if len(closes) < 35:  # Needs enough data
        return 0.0, 0.0, 0.0
    
    # Calculate EMAs
    ema12_series = calculate_ema_series(closes, 12)
    ema26_series = calculate_ema_series(closes, 26)
    
    # MACD line (only valid from period 26 onward)
    macd_series = ema12_series - ema26_series
    macd_series[:25] = 0  # Zero out invalid values
    
    # Signal is the EMA9 of the MACD (from period 26 onward)
    valid_macd = macd_series[25:]
    if len(valid_macd) >= 9:
        signal_series = calculate_ema_series(valid_macd, 9)
        signal_line = signal_series[-1]
    else:
        signal_line = float(np.mean(valid_macd)) if len(valid_macd) > 0 else 0.0
    
    macd_line = macd_series[-1]
    histogram = macd_line - signal_line
    
    return float(macd_line), float(signal_line), float(histogram)


def calculate_adx(highs: np.ndarray, lows: np.ndarray, closes: np.ndarray, 
                  period: int = 14) -> Tuple[float, float, float]:
    """
    Calculates ADX (Average Directional Index), +DI and -DI.
    
    ADX measures the STRENGTH of the trend, not its direction.
    
    Args:
        highs: Array of highs
        lows: Array of lows
        closes: Array of closing prices
        period: Period (default: 14)
    
    Returns:
        Tuple (adx, plus_di, minus_di)
    
    Interpretation:
        ADX < 20: Weak trend or sideways market
        ADX 20-25: Trend starting
        ADX 25-50: Strong trend
        ADX > 50: Very strong trend
        +DI > -DI: Uptrend
        -DI > +DI: Downtrend
    """
    if len(closes) < period + 1:
        return 20.0, 25.0, 25.0
    
    tr_list: List[float] = []
    plus_dm_list: List[float] = []
    minus_dm_list: List[float] = []
    
    for i in range(1, len(closes)):
        high = highs[i]
        low = lows[i]
        prev_high = highs[i-1]
        prev_low = lows[i-1]
        prev_close = closes[i-1]
        
        # True Range
        tr = max(high - low, abs(high - prev_close), abs(low - prev_close))
        tr_list.append(tr)
        
        # Directional Movement
        up_move = high - prev_high
        down_move = prev_low - low
        
        plus_dm = up_move if up_move > down_move and up_move > 0 else 0
        minus_dm = down_move if down_move > up_move and down_move > 0 else 0
        
        plus_dm_list.append(plus_dm)
        minus_dm_list.append(minus_dm)
    
    if len(tr_list) < period:
        return 20.0, 25.0, 25.0
    
    # Wilder's Smoothing
    def wilder_smooth(data: List[float], period: int) -> List[float]:
        if len(data) < period:
            return data
        smoothed = [sum(data[:period])]
        for i in range(period, len(data)):
            smoothed.append(smoothed[-1] - (smoothed[-1] / period) + data[i])
        return smoothed
    
    atr_smooth = wilder_smooth(tr_list, period)
    plus_dm_smooth = wilder_smooth(plus_dm_list, period)
    minus_dm_smooth = wilder_smooth(minus_dm_list, period)
    
    if len(atr_smooth) == 0 or atr_smooth[-1] == 0:
        return 20.0, 25.0, 25.0
    
    # +DI and -DI
    plus_di = (plus_dm_smooth[-1] / atr_smooth[-1]) * 100
    minus_di = (minus_dm_smooth[-1] / atr_smooth[-1]) * 100
    
    # DX and ADX
    dx_list: List[float] = []
    for i in range(len(atr_smooth)):
        if atr_smooth[i] == 0:
            dx_list.append(0)
            continue
        pdi = (plus_dm_smooth[i] / atr_smooth[i]) * 100
        mdi = (minus_dm_smooth[i] / atr_smooth[i]) * 100
        if pdi + mdi > 0:
            dx_list.append(abs(pdi - mdi) / (pdi + mdi) * 100)
        else:
            dx_list.append(0)
    
    # ADX is the smoothed average of DX
    if len(dx_list) >= period:
        adx_smooth = wilder_smooth(dx_list, period)
        adx = adx_smooth[-1] / period if adx_smooth else 20.0
    else:
        adx = np.mean(dx_list) if dx_list else 20.0
    
    return float(adx), float(plus_di), float(minus_di)


def analyze_trend(closes: np.ndarray, sma20: float, sma50: float, sma200: float,
                  ema9: float, ema20: float, adx: float, plus_di: float, 
                  minus_di: float) -> dict:
    """
    Analyzes the trend based on multiple indicators.
    
    Args:
        closes: Array of closing prices
        sma20, sma50, sma200: Simple moving averages
        ema9, ema20: Exponential moving averages
        adx, plus_di, minus_di: Directional indicators
    
    Returns:
        Dict with trend analysis
    """
    current_price = closes[-1]
    
    # Trend direction
    if plus_di > minus_di and current_price > sma20 > sma50:
        direction = "ALTA"
    elif minus_di > plus_di and current_price < sma20 < sma50:
        direction = "BAIXA"
    else:
        direction = "LATERAL"
    
    # Trend strength based on ADX
    if adx < 20:
        strength = "FRACA"
        strength_score = 1
    elif adx < 25:
        strength = "INICIANDO"
        strength_score = 2
    elif adx < 40:
        strength = "MODERADA"
        strength_score = 3
    elif adx < 50:
        strength = "FORTE"
        strength_score = 4
    else:
        strength = "MUITO_FORTE"
        strength_score = 5
    
    # Golden Cross / Death Cross
    golden_cross = sma20 > sma50 and ema9 > ema20
    death_cross = sma20 < sma50 and ema9 < ema20
    
    # Position relative to SMA200 (long-term trend)
    above_sma200 = current_price > sma200
    
    return {
        "direction": direction,
        "strength": strength,
        "strength_score": strength_score,
        "adx": round(adx, 1),
        "plus_di": round(plus_di, 1),
        "minus_di": round(minus_di, 1),
        "golden_cross": golden_cross,
        "death_cross": death_cross,
        "above_sma200": above_sma200,
        "bullish_alignment": current_price > ema9 > ema20 > sma50,
        "bearish_alignment": current_price < ema9 < ema20 < sma50,
    }
