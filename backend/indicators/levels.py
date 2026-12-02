"""
Price Levels - Fibonacci, Support and Resistance
"""

import numpy as np
from typing import Dict, List


def calculate_fibonacci_levels(highs: np.ndarray, lows: np.ndarray, 
                               lookback: int = 50) -> Dict:
    """
    Calculates Fibonacci Retracement levels.
    
    Args:
        highs: Array of highs
        lows: Array of lows
        lookback: Period to search for the swing high/low
    
    Returns:
        Dict with Fibonacci levels
    
    Interpretation:
        38.2%, 50%, 61.8%: Main retracement levels
        61.8%: Golden Ratio (most important)
    """
    if len(highs) < lookback:
        lookback = len(highs)
    
    if lookback < 5:
        return {}
    
    swing_high = float(np.max(highs[-lookback:]))
    swing_low = float(np.min(lows[-lookback:]))
    diff = swing_high - swing_low
    
    return {
        "swing_high": round(swing_high, 2),
        "swing_low": round(swing_low, 2),
        "fib_0": round(swing_high, 2),
        "fib_236": round(swing_high - diff * 0.236, 2),
        "fib_382": round(swing_high - diff * 0.382, 2),
        "fib_500": round(swing_high - diff * 0.500, 2),
        "fib_618": round(swing_high - diff * 0.618, 2),
        "fib_786": round(swing_high - diff * 0.786, 2),
        "fib_100": round(swing_low, 2),
        # Extensions
        "fib_ext_1272": round(swing_high + diff * 0.272, 2),
        "fib_ext_1618": round(swing_high + diff * 0.618, 2),
    }


def find_support_resistance(closes: np.ndarray, highs: np.ndarray, lows: np.ndarray, 
                            window: int = 5, num_levels: int = 3) -> Dict:
    """
    Automatically identifies support and resistance levels.
    
    Args:
        closes: Array of closing prices
        highs: Array of highs
        lows: Array of lows
        window: Window used to identify pivots
        num_levels: Number of levels to return
    
    Returns:
        Dict with supports and resistances
    """
    if len(closes) < window * 2:
        return {
            "supports": [],
            "resistances": [],
            "nearest_support": None,
            "nearest_resistance": None,
        }
    
    pivots_high: List[float] = []
    pivots_low: List[float] = []
    
    # Find pivot points
    for i in range(window, len(closes) - window):
        # Pivot High
        if highs[i] == max(highs[i-window:i+window+1]):
            pivots_high.append(float(highs[i]))
        
        # Pivot Low
        if lows[i] == min(lows[i-window:i+window+1]):
            pivots_low.append(float(lows[i]))
    
    current_price = closes[-1]
    
    # Group nearby levels (within 2%)
    def cluster_levels(levels: List[float], threshold: float = 0.02) -> List[float]:
        if not levels:
            return []
        sorted_levels = sorted(levels)
        clusters: List[List[float]] = [[sorted_levels[0]]]
        
        for level in sorted_levels[1:]:
            if clusters[-1][-1] > 0 and abs(level - clusters[-1][-1]) / clusters[-1][-1] < threshold:
                clusters[-1].append(level)
            else:
                clusters.append([level])
        
        return [float(np.mean(c)) for c in clusters]
    
    all_pivots_high = cluster_levels(pivots_high)
    all_pivots_low = cluster_levels(pivots_low)
    
    # Resistances: above the current price
    resistances = sorted([p for p in all_pivots_high if p > current_price])[:num_levels]
    
    # Supports: below the current price
    supports = sorted([p for p in all_pivots_low if p < current_price], reverse=True)[:num_levels]
    
    return {
        "supports": [round(s, 2) for s in supports],
        "resistances": [round(r, 2) for r in resistances],
        "nearest_support": round(supports[0], 2) if supports else None,
        "nearest_resistance": round(resistances[0], 2) if resistances else None,
    }


def calculate_pivot_points(high: float, low: float, close: float) -> Dict:
    """
    Calculates classic Pivot Points.
    
    Args:
        high: High of the previous period
        low: Low of the previous period
        close: Close of the previous period
    
    Returns:
        Dict with pivot levels
    """
    pivot = (high + low + close) / 3
    
    r1 = 2 * pivot - low
    s1 = 2 * pivot - high
    
    r2 = pivot + (high - low)
    s2 = pivot - (high - low)
    
    r3 = high + 2 * (pivot - low)
    s3 = low - 2 * (high - pivot)
    
    return {
        "pivot": round(pivot, 2),
        "r1": round(r1, 2),
        "r2": round(r2, 2),
        "r3": round(r3, 2),
        "s1": round(s1, 2),
        "s2": round(s2, 2),
        "s3": round(s3, 2),
    }


def analyze_price_levels(current_price: float, fibonacci: Dict, 
                         support_resistance: Dict) -> Dict:
    """
    Analyzes the price position relative to the key levels.
    
    Args:
        current_price: Current price
        fibonacci: Fibonacci levels
        support_resistance: Supports and resistances
    
    Returns:
        Dict with level analysis
    """
    analysis = {
        "near_support": False,
        "near_resistance": False,
        "near_fibonacci": None,
        "potential_bounce": False,
        "potential_breakout": False,
    }
    
    # Check proximity to support
    nearest_support = support_resistance.get("nearest_support")
    if nearest_support and current_price > 0:
        distance_pct = (current_price - nearest_support) / current_price * 100
        if distance_pct < 2:
            analysis["near_support"] = True
            analysis["potential_bounce"] = True
    
    # Check proximity to resistance
    nearest_resistance = support_resistance.get("nearest_resistance")
    if nearest_resistance and current_price > 0:
        distance_pct = (nearest_resistance - current_price) / current_price * 100
        if distance_pct < 2:
            analysis["near_resistance"] = True
            analysis["potential_breakout"] = True
    
    # Check Fibonacci levels
    if fibonacci:
        fib_levels = ["fib_382", "fib_500", "fib_618"]
        for level_name in fib_levels:
            level_value = fibonacci.get(level_name)
            if level_value and current_price > 0:
                distance_pct = abs(current_price - level_value) / current_price * 100
                if distance_pct < 1.5:
                    analysis["near_fibonacci"] = level_name.replace("fib_", "") + "%"
                    break
    
    return analysis
