"""
Candlestick Pattern Detection
"""

import numpy as np
from typing import Dict, List


def is_downtrend(closes: np.ndarray, lookback: int = 5) -> bool:
    """
    Checks whether there is a downtrend over the last N candles.
    
    Args:
        closes: Array of closing prices
        lookback: Number of candles to check
    
    Returns:
        True if there is a downtrend
    """
    if len(closes) < lookback + 1:
        lookback = max(2, len(closes) - 1)
    return closes[-2] < closes[-lookback]


def is_uptrend(closes: np.ndarray, lookback: int = 5) -> bool:
    """
    Checks whether there is an uptrend over the last N candles.
    
    Args:
        closes: Array of closing prices
        lookback: Number of candles to check
    
    Returns:
        True if there is an uptrend
    """
    if len(closes) < lookback + 1:
        lookback = max(2, len(closes) - 1)
    return closes[-2] > closes[-lookback]


def detect_candlestick_patterns(opens: np.ndarray, highs: np.ndarray, 
                                 lows: np.ndarray, closes: np.ndarray) -> List[Dict]:
    """
    Detects candlestick patterns in the last candles.
    
    Args:
        opens: Array of opening prices
        highs: Array of highs
        lows: Array of lows
        closes: Array of closing prices
    
    Returns:
        List of detected patterns
    """
    patterns: List[Dict] = []
    
    if len(closes) < 3:
        return patterns
    
    # Last 3 candles
    o1, o2, o3 = opens[-3], opens[-2], opens[-1]
    h1, h2, h3 = highs[-3], highs[-2], highs[-1]
    l1, l2, l3 = lows[-3], lows[-2], lows[-1]
    c1, c2, c3 = closes[-3], closes[-2], closes[-1]
    
    # Body sizes
    body1 = abs(c1 - o1)
    body2 = abs(c2 - o2)
    body3 = abs(c3 - o3)
    range3 = h3 - l3
    
    # Threshold for a small body
    avg_body = np.mean([body1, body2, body3])
    
    # ========== BULLISH PATTERNS ==========
    
    # Hammer - in a downtrend
    # The hammer can have a body of any color; the defining feature is the wicks
    if range3 > 0:
        lower_shadow = min(o3, c3) - l3
        upper_shadow = h3 - max(o3, c3)
        # Lower wick at least 2x the body, small upper wick
        if lower_shadow >= body3 * 2 and upper_shadow <= body3 * 0.5:
            # Check downtrend context
            if is_downtrend(closes):
                patterns.append({
                    "name": "Martelo",
                    "type": "BULLISH",
                    "strength": "MODERATE",
                    "description": "Possível reversão de alta após tendência de baixa",
                    "reliability": 65
                })
    
    # Bullish Engulfing
    if c2 < o2 and c3 > o3:  # Yesterday down, today up
        if o3 <= c2 and c3 >= o2:  # Today engulfs yesterday
            patterns.append({
                "name": "Engolfo de Alta",
                "type": "BULLISH",
                "strength": "STRONG",
                "description": "Sinal forte de reversão de alta",
                "reliability": 75
            })
    
    # Morning Star (3 candles) - FIXED
    # 1st candle: down (c1 < o1)
    # 2nd candle: small body (indecision)
    # 3rd candle: up (c3 > o3), closing above the midpoint of the 1st
    if c1 < o1 and body2 < avg_body * 0.5 and c3 > o3:
        if c3 > (o1 + c1) / 2:
            patterns.append({
                "name": "Morning Star",
                "type": "BULLISH",
                "strength": "STRONG",
                "description": "Padrão de reversão de alta de 3 candles",
                "reliability": 80
            })
    
    # Piercing Line
    if c2 < o2 and c3 > o3:
        if o3 < l2 and c3 > (o2 + c2) / 2 and c3 < o2:
            patterns.append({
                "name": "Piercing Line",
                "type": "BULLISH",
                "strength": "MEDIUM",
                "description": "Sinal de reversão de alta",
                "reliability": 65
            })
    
    # Three White Soldiers - IMPROVED
    if len(closes) >= 4:
        o0 = opens[-4]
        c0 = closes[-4]
        h0, h1_full, h2_full = highs[-4], highs[-3], highs[-2]
        
        # 3 consecutive bullish candles
        is_bullish_1 = c1 > o1
        is_bullish_2 = c2 > o2
        is_bullish_3 = c3 > o3
        
        # Rising closes
        rising_closes = c1 > c0 and c2 > c1 and c3 > c2
        
        # Bodies must be relatively large (> 50% of the range)
        range1 = h1 - l1
        range2 = h2 - l2
        large_body_1 = body1 > range1 * 0.5 if range1 > 0 else False
        large_body_2 = body2 > range2 * 0.5 if range2 > 0 else False
        large_body_3 = body3 > range3 * 0.5 if range3 > 0 else False
        
        # Each candle opens within the body of the previous one (or near it)
        opens_within_1 = o2 >= o1 and o2 <= c1
        opens_within_2 = o3 >= o2 and o3 <= c2
        
        # Small upper wicks (< 30% of the body)
        upper_shadow_1 = h1 - c1
        upper_shadow_2 = h2 - c2
        upper_shadow_3 = h3 - c3
        small_shadows = (upper_shadow_1 < body1 * 0.3 and 
                        upper_shadow_2 < body2 * 0.3 and 
                        upper_shadow_3 < body3 * 0.3)
        
        if (is_bullish_1 and is_bullish_2 and is_bullish_3 and
            rising_closes and
            large_body_1 and large_body_2 and large_body_3):
            # Basic pattern detected, strength depends on the extra validations
            if opens_within_1 and opens_within_2 and small_shadows:
                patterns.append({
                    "name": "Three White Soldiers",
                    "type": "BULLISH",
                    "strength": "STRONG",
                    "description": "Forte padrão de continuação de alta",
                    "reliability": 85
                })
            else:
                patterns.append({
                    "name": "Three White Soldiers",
                    "type": "BULLISH",
                    "strength": "MEDIUM",
                    "description": "Padrão de continuação de alta",
                    "reliability": 70
                })
    
    # ========== BEARISH PATTERNS ==========
    
    # Shooting Star - in an uptrend - FIXED
    if range3 > 0:
        upper_shadow = h3 - max(o3, c3)
        lower_shadow = min(o3, c3) - l3
        # Upper wick at least 2x the body, small lower wick
        if upper_shadow >= body3 * 2 and lower_shadow <= body3 * 0.5:
            # Check uptrend context
            if is_uptrend(closes):
                patterns.append({
                    "name": "Estrela Cadente",
                    "type": "BEARISH",
                    "strength": "MEDIUM",
                    "description": "Possível reversão de baixa após tendência de alta",
                    "reliability": 65
                })
    
    # Bearish Engulfing
    if c2 > o2 and c3 < o3:  # Yesterday up, today down
        if o3 >= c2 and c3 <= o2:  # Today engulfs yesterday
            patterns.append({
                "name": "Engolfo de Baixa",
                "type": "BEARISH",
                "strength": "STRONG",
                "description": "Sinal forte de reversão de baixa",
                "reliability": 75
            })
    
    # Evening Star (3 candles)
    # 1st candle: up (c1 > o1)
    # 2nd candle: small body (indecision)
    # 3rd candle: down (c3 < o3), closing below the midpoint of the 1st
    if c1 > o1 and body2 < avg_body * 0.5 and c3 < o3:
        if c3 < (o1 + c1) / 2:
            patterns.append({
                "name": "Evening Star",
                "type": "BEARISH",
                "strength": "STRONG",
                "description": "Padrão de reversão de baixa de 3 candles",
                "reliability": 80
            })
    
    # Dark Cloud Cover
    if c2 > o2 and c3 < o3:
        if o3 > h2 and c3 < (o2 + c2) / 2 and c3 > o2:
            patterns.append({
                "name": "Dark Cloud Cover",
                "type": "BEARISH",
                "strength": "MEDIUM",
                "description": "Sinal de reversão de baixa",
                "reliability": 65
            })
    
    # Three Black Crows - IMPROVED
    if len(closes) >= 4:
        o0 = opens[-4]
        c0 = closes[-4]
        
        # 3 consecutive bearish candles
        is_bearish_1 = c1 < o1
        is_bearish_2 = c2 < o2
        is_bearish_3 = c3 < o3
        
        # Falling closes
        falling_closes = c1 < c0 and c2 < c1 and c3 < c2
        
        # Bodies must be relatively large (> 50% of the range)
        range1 = h1 - l1
        range2 = h2 - l2
        large_body_1 = body1 > range1 * 0.5 if range1 > 0 else False
        large_body_2 = body2 > range2 * 0.5 if range2 > 0 else False
        large_body_3 = body3 > range3 * 0.5 if range3 > 0 else False
        
        # Each candle opens within the body of the previous one (or near it)
        opens_within_1 = o2 <= o1 and o2 >= c1
        opens_within_2 = o3 <= o2 and o3 >= c2
        
        # Small lower wicks (< 30% of the body)
        lower_shadow_1 = c1 - l1
        lower_shadow_2 = c2 - l2
        lower_shadow_3 = c3 - l3
        small_shadows = (lower_shadow_1 < body1 * 0.3 and 
                        lower_shadow_2 < body2 * 0.3 and 
                        lower_shadow_3 < body3 * 0.3)
        
        if (is_bearish_1 and is_bearish_2 and is_bearish_3 and
            falling_closes and
            large_body_1 and large_body_2 and large_body_3):
            # Basic pattern detected, strength depends on the extra validations
            if opens_within_1 and opens_within_2 and small_shadows:
                patterns.append({
                    "name": "Three Black Crows",
                    "type": "BEARISH",
                    "strength": "STRONG",
                    "description": "Forte padrão de continuação de baixa",
                    "reliability": 85
                })
            else:
                patterns.append({
                    "name": "Three Black Crows",
                    "type": "BEARISH",
                    "strength": "MEDIUM",
                    "description": "Padrão de continuação de baixa",
                    "reliability": 70
                })
    
    # Hanging Man (at top) - FIXED
    # Similar to the Hammer but in an uptrend
    if range3 > 0:
        lower_shadow = min(o3, c3) - l3
        upper_shadow = h3 - max(o3, c3)
        # Same proportions as the Hammer
        if lower_shadow >= body3 * 2 and upper_shadow <= body3 * 0.5:
            # Check uptrend context
            if is_uptrend(closes):
                patterns.append({
                    "name": "Hanging Man",
                    "type": "BEARISH",
                    "strength": "MEDIUM",
                    "description": "Possível reversão de baixa em topo",
                    "reliability": 60
                })
    
    # ========== NEUTRAL PATTERNS ==========
    
    # Doji
    if range3 > 0 and body3 < range3 * 0.1:
        patterns.append({
            "name": "Doji",
            "type": "NEUTRAL",
            "strength": "MEDIUM",
            "description": "Indecisão - possível reversão",
            "reliability": 50
        })
    
    # Spinning Top
    elif range3 > 0 and body3 < range3 * 0.3:
        upper_shadow = h3 - max(o3, c3)
        lower_shadow = min(o3, c3) - l3
        if upper_shadow > body3 and lower_shadow > body3:
            patterns.append({
                "name": "Spinning Top",
                "type": "NEUTRAL",
                "strength": "WEAK",
                "description": "Indecisão no mercado",
                "reliability": 40
            })
    
    return patterns


def get_pattern_score(patterns: List[Dict]) -> int:
    """
    Calculates the score based on the detected candlestick patterns.
    
    Args:
        patterns: List of detected patterns
    
    Returns:
        Score from -20 to +20
    """
    score = 0
    
    strength_map = {
        "STRONG": 10,
        "MEDIUM": 5,
        "WEAK": 2,
    }
    
    for pattern in patterns:
        strength = strength_map.get(pattern.get("strength", "WEAK"), 2)
        pattern_type = pattern.get("type", "NEUTRAL")
        
        if pattern_type == "BULLISH":
            score += strength
        elif pattern_type == "BEARISH":
            score -= strength
    
    # Limit the score
    return max(-20, min(20, score))
