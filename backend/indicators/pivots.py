"""
Pivot Points - Support and Resistance Levels

Pivot Points are used by professional traders to identify potential support
and resistance levels for the upcoming trading session.

Methods Implemented:
1. Standard (Classic) - Most commonly used
2. Fibonacci - Uses Fibonacci ratios for more precise levels

All methods calculate:
- PP (Pivot Point) - The central reference level
- R1, R2, R3 (Resistances) - Levels above the pivot
- S1, S2, S3 (Supports) - Levels below the pivot
"""

import numpy as np
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class PivotLevels:
    """Represents calculated pivot levels for one method."""
    method: str
    pivot: float
    r1: float
    r2: float
    r3: float
    s1: float
    s2: float
    s3: float


@dataclass
class PivotAnalysis:
    """Complete pivot analysis with Standard and Fibonacci methods."""
    standard: PivotLevels
    fibonacci: PivotLevels
    current_price: float
    nearest_support: float
    nearest_resistance: float
    price_position: str  # "ABOVE_R3", "BETWEEN_R2_R3", etc.


def calculate_standard_pivots(high: float, low: float, close: float) -> PivotLevels:
    """
    Calculate Standard (Classic) Pivot Points.
    
    The most widely used pivot calculation method.
    
    Formulas:
    - PP = (High + Low + Close) / 3
    - R1 = (2 × PP) - Low
    - R2 = PP + (High - Low)
    - R3 = High + 2 × (PP - Low)
    - S1 = (2 × PP) - High
    - S2 = PP - (High - Low)
    - S3 = Low - 2 × (High - PP)
    
    Args:
        high: Previous period high
        low: Previous period low
        close: Previous period close
    
    Returns:
        PivotLevels with Standard pivots
    """
    pp = (high + low + close) / 3
    
    r1 = (2 * pp) - low
    r2 = pp + (high - low)
    r3 = high + 2 * (pp - low)
    
    s1 = (2 * pp) - high
    s2 = pp - (high - low)
    s3 = low - 2 * (high - pp)
    
    return PivotLevels(
        method="STANDARD",
        pivot=round(pp, 2),
        r1=round(r1, 2),
        r2=round(r2, 2),
        r3=round(r3, 2),
        s1=round(s1, 2),
        s2=round(s2, 2),
        s3=round(s3, 2)
    )


def calculate_fibonacci_pivots(high: float, low: float, close: float) -> PivotLevels:
    """
    Calculate Fibonacci Pivot Points.
    
    Uses Fibonacci retracement ratios (38.2%, 61.8%, 100%) for levels.
    
    Formulas:
    - PP = (High + Low + Close) / 3
    - R1 = PP + 0.382 × (High - Low)
    - R2 = PP + 0.618 × (High - Low)
    - R3 = PP + 1.000 × (High - Low)
    - S1 = PP - 0.382 × (High - Low)
    - S2 = PP - 0.618 × (High - Low)
    - S3 = PP - 1.000 × (High - Low)
    
    Args:
        high: Previous period high
        low: Previous period low
        close: Previous period close
    
    Returns:
        PivotLevels with Fibonacci pivots
    """
    pp = (high + low + close) / 3
    range_hl = high - low
    
    r1 = pp + 0.382 * range_hl
    r2 = pp + 0.618 * range_hl
    r3 = pp + 1.000 * range_hl
    
    s1 = pp - 0.382 * range_hl
    s2 = pp - 0.618 * range_hl
    s3 = pp - 1.000 * range_hl
    
    return PivotLevels(
        method="FIBONACCI",
        pivot=round(pp, 2),
        r1=round(r1, 2),
        r2=round(r2, 2),
        r3=round(r3, 2),
        s1=round(s1, 2),
        s2=round(s2, 2),
        s3=round(s3, 2)
    )



def find_nearest_levels(price: float, pivots: PivotLevels) -> Dict:
    """
    Find the nearest support and resistance from pivot levels.
    
    Args:
        price: Current price
        pivots: PivotLevels to analyze
    
    Returns:
        Dict with nearest support, resistance, and position description
    """
    levels = [
        ("S3", pivots.s3),
        ("S2", pivots.s2),
        ("S1", pivots.s1),
        ("PP", pivots.pivot),
        ("R1", pivots.r1),
        ("R2", pivots.r2),
        ("R3", pivots.r3),
    ]
    
    # Sort by price
    levels_sorted = sorted(levels, key=lambda x: x[1])
    
    # Find position
    nearest_support = None
    nearest_resistance = None
    position = ""
    
    for i, (name, level) in enumerate(levels_sorted):
        if level > price:
            nearest_resistance = level
            if i > 0:
                nearest_support = levels_sorted[i-1][1]
                position = f"BETWEEN_{levels_sorted[i-1][0]}_{name}"
            else:
                position = f"BELOW_{name}"
            break
    else:
        # Price is above all levels
        nearest_support = levels_sorted[-1][1]
        position = f"ABOVE_{levels_sorted[-1][0]}"
    
    return {
        "nearest_support": nearest_support,
        "nearest_resistance": nearest_resistance,
        "position": position
    }


def calculate_pivot_score(current_price: float, pivots: PivotLevels) -> int:
    """
    Calculate score modifier based on pivot point analysis.
    
    Score logic:
    - Price near S1/S2/S3 = positive (potential bounce)
    - Price near R1/R2/R3 = negative (potential rejection)
    - Price near PP = neutral
    
    Args:
        current_price: Current price
        pivots: Standard pivot levels
    
    Returns:
        Score modifier (-5 to +5)
    """
    score = 0
    
    # Calculate distance to each level as percentage
    def dist_pct(level):
        return abs(current_price - level) / level * 100 if level > 0 else 100
    
    # Check proximity to supports (positive score - potential bounce)
    if dist_pct(pivots.s1) < 1:
        score += 3
    elif dist_pct(pivots.s2) < 1:
        score += 4
    elif dist_pct(pivots.s3) < 1:
        score += 5
    
    # Check proximity to resistances (negative score - potential rejection)
    if dist_pct(pivots.r1) < 1:
        score -= 3
    elif dist_pct(pivots.r2) < 1:
        score -= 4
    elif dist_pct(pivots.r3) < 1:
        score -= 5
    
    # Above pivot is slightly bullish, below is slightly bearish
    if current_price > pivots.pivot and score == 0:
        score += 1
    elif current_price < pivots.pivot and score == 0:
        score -= 1
    
    return max(-5, min(5, score))


def analyze_pivots(highs: np.ndarray, lows: np.ndarray, closes: np.ndarray,
                    opens: np.ndarray, current_price: Optional[float] = None) -> Dict:
    """
    Main Pivot Points analysis function.
    
    Calculates Standard and Fibonacci pivot methods and provides analysis.
    
    Args:
        highs: Array of highs (uses previous period)
        lows: Array of lows (uses previous period)
        closes: Array of closes (uses previous period)
        opens: Array of opens (not used, kept for API compatibility)
        current_price: Current price (if None, uses last close)
    
    Returns:
        Dict with complete pivot analysis
    """
    if len(highs) < 2:
        return {
            "valid": False,
            "error": "Insufficient data for pivot calculation"
        }
    
    # Use previous period values
    prev_high = float(highs[-2])
    prev_low = float(lows[-2])
    prev_close = float(closes[-2])
    
    # Current price
    price = current_price if current_price is not None else float(closes[-1])
    
    # Calculate Standard and Fibonacci methods
    standard = calculate_standard_pivots(prev_high, prev_low, prev_close)
    fibonacci = calculate_fibonacci_pivots(prev_high, prev_low, prev_close)
    
    # Find nearest levels using standard pivots
    nearest = find_nearest_levels(price, standard)
    
    # Calculate score
    score_modifier = calculate_pivot_score(price, standard)
    
    # Generate user summary
    user_summary = _generate_pivot_summary(price, standard, nearest)
    
    def pivot_to_dict(p: PivotLevels) -> Dict:
        return {
            "method": p.method,
            "pivot": p.pivot,
            "r1": p.r1,
            "r2": p.r2,
            "r3": p.r3,
            "s1": p.s1,
            "s2": p.s2,
            "s3": p.s3
        }
    
    return {
        "valid": True,
        "current_price": round(price, 2),
        "standard": pivot_to_dict(standard),
        "fibonacci": pivot_to_dict(fibonacci),
        "nearest_support": nearest["nearest_support"],
        "nearest_resistance": nearest["nearest_resistance"],
        "price_position": nearest["position"],
        "score_modifier": score_modifier,
        "user_summary": user_summary
    }


def _generate_pivot_summary(price: float, pivots: PivotLevels, nearest: Dict) -> str:
    """
    Generate user-friendly summary in Portuguese.
    """
    parts = []
    
    # Position relative to PP
    if price > pivots.r2:
        parts.append("📈 Preço ACIMA de R2 - Tendência forte, atenção ao esgotamento")
    elif price > pivots.r1:
        parts.append("📈 Preço ACIMA de R1 - Altista, R2 é próximo alvo")
    elif price > pivots.pivot:
        parts.append("⬆️ Preço ACIMA do Pivot - Levemente altista")
    elif price > pivots.s1:
        parts.append("⬇️ Preço ABAIXO do Pivot - Levemente baixista")
    elif price > pivots.s2:
        parts.append("📉 Preço ABAIXO de S1 - Baixista, S2 é próximo suporte")
    else:
        parts.append("📉 Preço ABAIXO de S2 - Tendência forte de baixa, atenção à reversão")
    
    # Nearest levels
    if nearest["nearest_support"]:
        dist_support = (price - nearest["nearest_support"]) / price * 100
        parts.append(f"Suporte: {nearest['nearest_support']:.2f} ({dist_support:.1f}% abaixo)")
    
    if nearest["nearest_resistance"]:
        dist_resistance = (nearest["nearest_resistance"] - price) / price * 100
        parts.append(f"Resistência: {nearest['nearest_resistance']:.2f} ({dist_resistance:.1f}% acima)")
    
    # Key levels
    parts.append(f"Pivot: {pivots.pivot:.2f} | S1: {pivots.s1:.2f} | R1: {pivots.r1:.2f}")
    
    return " | ".join(parts)
