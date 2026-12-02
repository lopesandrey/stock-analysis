"""
Fair Value Gap (FVG) Detection

Identifies fair value gaps (areas of supply/demand imbalance).
FVGs act as price attraction zones.
"""

import numpy as np
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class FairValueGap:
    """Represents a Fair Value Gap."""
    type: str  # "BULLISH" or "BEARISH"
    top: float
    bottom: float
    size: float
    size_pct: float
    candle_index: int
    filled: bool
    fill_percentage: float


def find_bullish_fvg(opens: np.ndarray, highs: np.ndarray,
                      lows: np.ndarray, closes: np.ndarray,
                      min_gap_pct: float = 0.3,
                      min_body_multiplier: float = 1.5) -> List[Dict]:
    """
    Find Bullish Fair Value Gaps.
    
    Bullish FVG occurs when:
    - Candle 2 closes higher with large body (impulsive move)
    - Low of candle 3 > High of candle 1 (gap)
    
    Args:
        opens, highs, lows, closes: OHLC arrays
        min_gap_pct: Minimum gap size as percentage
        min_body_multiplier: Minimum body multiplier vs average
    
    Returns:
        List of bullish FVGs
    """
    fvgs: List[Dict] = []
    
    if len(closes) < 3:
        return fvgs
    
    bodies = np.abs(closes - opens)
    avg_body = np.mean(bodies) if len(bodies) > 0 else 0
    
    for i in range(2, len(closes)):
        candle1_high = highs[i - 2]
        candle2_close = closes[i - 1]
        candle2_open = opens[i - 1]
        candle2_body = abs(candle2_close - candle2_open)
        candle3_low = lows[i]
        
        if candle2_close <= candle2_open:
            continue
        
        if avg_body > 0 and candle2_body < avg_body * min_body_multiplier:
            continue
        
        if candle3_low > candle1_high:
            gap_size = candle3_low - candle1_high
            gap_pct = (gap_size / candle1_high) * 100 if candle1_high > 0 else 0
            
            if gap_pct >= min_gap_pct:
                fvgs.append({
                    "type": "BULLISH",
                    "top": round(float(candle3_low), 2),
                    "bottom": round(float(candle1_high), 2),
                    "size": round(float(gap_size), 4),
                    "size_pct": round(gap_pct, 2),
                    "candle_index": i - 1,
                    "filled": False,
                    "fill_percentage": 0.0,
                    "impulse_strength": round(candle2_body / avg_body, 2) if avg_body > 0 else 1.0
                })
    
    return fvgs


def find_bearish_fvg(opens: np.ndarray, highs: np.ndarray,
                      lows: np.ndarray, closes: np.ndarray,
                      min_gap_pct: float = 0.3,
                      min_body_multiplier: float = 1.5) -> List[Dict]:
    """
    Finds bearish Fair Value Gaps (Bearish FVG).
    
    Bearish FVG occurs when:
    - Candle 2 closes lower with a large body (impulsive move)
    - High of candle 3 < Low of candle 1 (gap)
    
    Args:
        opens, highs, lows, closes: OHLC arrays
        min_gap_pct: Minimum gap size as a percentage
        min_body_multiplier: Minimum body multiplier of candle 2 vs the average
    
    Returns:
        List of bearish FVGs
    """
    fvgs: List[Dict] = []
    
    if len(closes) < 3:
        return fvgs
    
    bodies = np.abs(closes - opens)
    avg_body = np.mean(bodies) if len(bodies) > 0 else 0
    
    for i in range(2, len(closes)):
        candle1_low = lows[i - 2]
        candle2_close = closes[i - 1]
        candle2_open = opens[i - 1]
        candle2_body = abs(candle2_close - candle2_open)
        candle3_high = highs[i]
        
        if candle2_close >= candle2_open:
            continue
        
        if avg_body > 0 and candle2_body < avg_body * min_body_multiplier:
            continue
        
        if candle3_high < candle1_low:
            gap_size = candle1_low - candle3_high
            gap_pct = (gap_size / candle3_high) * 100 if candle3_high > 0 else 0
            
            if gap_pct >= min_gap_pct:
                fvgs.append({
                    "type": "BEARISH",
                    "top": round(float(candle1_low), 2),
                    "bottom": round(float(candle3_high), 2),
                    "size": round(float(gap_size), 4),
                    "size_pct": round(gap_pct, 2),
                    "candle_index": i - 1,
                    "filled": False,
                    "fill_percentage": 0.0,
                    "impulse_strength": round(candle2_body / avg_body, 2) if avg_body > 0 else 1.0
                })
    
    return fvgs


def check_fvg_fill_status(fvgs: List[Dict], highs: np.ndarray, 
                           lows: np.ndarray) -> List[Dict]:
    """
    Checks which FVGs were filled (mitigated) by the price.
    
    A FVG is considered filled when the price returns and
    enters the gap zone.
    
    Args:
        fvgs: List of FVGs
        highs: Array of highs
        lows: Array of lows
    
    Returns:
        List of FVGs updated with the fill status
    """
    updated_fvgs: List[Dict] = []
    
    for fvg in fvgs:
        candle_idx = fvg["candle_index"]
        fvg_top = fvg["top"]
        fvg_bottom = fvg["bottom"]
        
        # Check candles after the FVG formation
        filled = False
        fill_pct = 0.0
        
        for i in range(candle_idx + 2, len(highs)):
            if fvg["type"] == "BULLISH":
                # Bullish FVG is filled when the price falls to the gap
                if lows[i] <= fvg_top:
                    filled = True
                    # Calculate how much of the gap was filled
                    fill_depth = fvg_top - max(lows[i], fvg_bottom)
                    gap_size = fvg_top - fvg_bottom
                    fill_pct = min(100, (fill_depth / gap_size) * 100) if gap_size > 0 else 0
                    break
            else:
                # Bearish FVG is filled when the price rises to the gap
                if highs[i] >= fvg_bottom:
                    filled = True
                    fill_depth = min(highs[i], fvg_top) - fvg_bottom
                    gap_size = fvg_top - fvg_bottom
                    fill_pct = min(100, (fill_depth / gap_size) * 100) if gap_size > 0 else 0
                    break
        
        fvg_copy = fvg.copy()
        fvg_copy["filled"] = filled
        fvg_copy["fill_percentage"] = round(fill_pct, 1)
        updated_fvgs.append(fvg_copy)
    
    return updated_fvgs


def find_nearest_unfilled_fvg(fvgs: List[Dict], current_price: float,
                               fvg_type: str = "ANY") -> Optional[Dict]:
    """
    Finds the unfilled FVG closest to the current price.
    
    Args:
        fvgs: List of FVGs
        current_price: Current price
        fvg_type: "BULLISH", "BEARISH" or "ANY"
    
    Returns:
        Closest FVG or None
    """
    unfilled = [f for f in fvgs if not f["filled"]]
    
    if fvg_type != "ANY":
        unfilled = [f for f in unfilled if f["type"] == fvg_type]
    
    if not unfilled:
        return None
    
    # Calculate the distance of each FVG
    for fvg in unfilled:
        mid_price = (fvg["top"] + fvg["bottom"]) / 2
        fvg["distance"] = abs(current_price - mid_price)
        fvg["distance_pct"] = abs((current_price - mid_price) / current_price) * 100
    
    # Return the closest one
    return min(unfilled, key=lambda x: x["distance"])


def calculate_fvg_score(fvgs: List[Dict], current_price: float) -> int:
    """
    Calculates the score modifier based on the FVGs.
    
    Args:
        fvgs: List of FVGs
        current_price: Current price
    
    Returns:
        Score modifier (-5 to +5)
    """
    score = 0
    
    unfilled_bullish = [f for f in fvgs if not f["filled"] and f["type"] == "BULLISH"]
    unfilled_bearish = [f for f in fvgs if not f["filled"] and f["type"] == "BEARISH"]
    
    # Bullish FVG below the price = possible support
    for fvg in unfilled_bullish:
        if fvg["bottom"] < current_price:
            distance_pct = ((current_price - fvg["top"]) / current_price) * 100
            if distance_pct < 5:  # Nearest
                score += 3  # Bullish FVG acting as support
    
    # Bearish FVG above the price = possible resistance
    for fvg in unfilled_bearish:
        if fvg["top"] > current_price:
            distance_pct = ((fvg["bottom"] - current_price) / current_price) * 100
            if distance_pct < 5:  # Nearest
                score -= 2  # Bearish FVG acting as resistance
    
    # Bonus if there is a clear FVG as target
    nearest_bullish = find_nearest_unfilled_fvg(unfilled_bullish, current_price, "BULLISH")
    if nearest_bullish and nearest_bullish["distance_pct"] < 3:
        score += 2  # Support target defined
    
    return max(-5, min(5, score))


def analyze_fair_value_gaps(opens: np.ndarray, highs: np.ndarray, 
                             lows: np.ndarray, closes: np.ndarray,
                             lookback: int = 50,
                             min_gap_pct: float = 0.3) -> Dict:
    """
    Main Fair Value Gap analysis function.
    
    Args:
        opens, highs, lows, closes: Arrays OHLC
        lookback: Analysis period
        min_gap_pct: Minimum gap size
    
    Returns:
        Dict with the complete FVG analysis
    """
    # Use only the recent period
    start_idx = max(0, len(closes) - lookback)
    opens_subset = opens[start_idx:]
    highs_subset = highs[start_idx:]
    lows_subset = lows[start_idx:]
    closes_subset = closes[start_idx:]
    
    current_price = float(closes[-1])
    
    # Find FVGs
    bullish_fvgs = find_bullish_fvg(opens_subset, highs_subset, 
                                     lows_subset, closes_subset, min_gap_pct)
    bearish_fvgs = find_bearish_fvg(opens_subset, highs_subset, 
                                     lows_subset, closes_subset, min_gap_pct)
    
    # Update fill status
    bullish_fvgs = check_fvg_fill_status(bullish_fvgs, highs_subset, lows_subset)
    bearish_fvgs = check_fvg_fill_status(bearish_fvgs, highs_subset, lows_subset)
    
    # Combine all FVGs
    all_fvgs = bullish_fvgs + bearish_fvgs
    
    # Find the closest unfilled ones
    nearest_bullish = find_nearest_unfilled_fvg(bullish_fvgs, current_price, "BULLISH")
    nearest_bearish = find_nearest_unfilled_fvg(bearish_fvgs, current_price, "BEARISH")
    nearest_any = find_nearest_unfilled_fvg(all_fvgs, current_price, "ANY")
    
    # Calculate score
    score_modifier = calculate_fvg_score(all_fvgs, current_price)
    
    # Count unfilled FVGs
    unfilled_bullish_count = len([f for f in bullish_fvgs if not f["filled"]])
    unfilled_bearish_count = len([f for f in bearish_fvgs if not f["filled"]])
    
    # Generate summary
    user_summary = _generate_fvg_summary(
        bullish_fvgs, bearish_fvgs, nearest_bullish, nearest_bearish,
        current_price
    )
    
    return {
        "bullish_fvgs": [
            {"top": f["top"], "bottom": f["bottom"], "filled": f["filled"]}
            for f in bullish_fvgs
        ],
        "bearish_fvgs": [
            {"top": f["top"], "bottom": f["bottom"], "filled": f["filled"]}
            for f in bearish_fvgs
        ],
        "unfilled_bullish_count": unfilled_bullish_count,
        "unfilled_bearish_count": unfilled_bearish_count,
        "nearest_bullish": {
            "top": nearest_bullish["top"],
            "bottom": nearest_bullish["bottom"],
            "distance_pct": round(nearest_bullish.get("distance_pct", 0), 2)
        } if nearest_bullish else None,
        "nearest_bearish": {
            "top": nearest_bearish["top"],
            "bottom": nearest_bearish["bottom"],
            "distance_pct": round(nearest_bearish.get("distance_pct", 0), 2)
        } if nearest_bearish else None,
        "nearest_unfilled": {
            "type": nearest_any["type"],
            "range": [nearest_any["bottom"], nearest_any["top"]],
            "distance_pct": round(nearest_any.get("distance_pct", 0), 2)
        } if nearest_any else None,
        "score_modifier": score_modifier,
        "user_summary": user_summary
    }


def _generate_fvg_summary(bullish_fvgs: List[Dict], bearish_fvgs: List[Dict],
                           nearest_bullish: Optional[Dict],
                           nearest_bearish: Optional[Dict],
                           current_price: float) -> str:
    """
    Generates a plain-language summary for the user.
    """
    parts = []
    
    unfilled_bullish = [f for f in bullish_fvgs if not f["filled"]]
    unfilled_bearish = [f for f in bearish_fvgs if not f["filled"]]
    
    # Count
    parts.append(f"FVGs não preenchidos: {len(unfilled_bullish)} Alta | {len(unfilled_bearish)} Baixa")
    
    # Nearest bullish FVG (support)
    if nearest_bullish:
        distance = nearest_bullish.get("distance_pct", 0)
        if nearest_bullish["top"] < current_price:
            parts.append(f"🟢 FVG de alta em {nearest_bullish['bottom']:.2f}-{nearest_bullish['top']:.2f} ({distance:.1f}% abaixo) - possível suporte")
        else:
            parts.append(f"📊 FVG de alta em {nearest_bullish['bottom']:.2f}-{nearest_bullish['top']:.2f}")
    
    # Nearest bearish FVG (resistance)
    if nearest_bearish:
        distance = nearest_bearish.get("distance_pct", 0)
        if nearest_bearish["bottom"] > current_price:
            parts.append(f"🔴 FVG de baixa em {nearest_bearish['bottom']:.2f}-{nearest_bearish['top']:.2f} ({distance:.1f}% acima) - possível resistência")
        else:
            parts.append(f"📊 FVG de baixa em {nearest_bearish['bottom']:.2f}-{nearest_bearish['top']:.2f}")
    
    # If there are no FVGs
    if not unfilled_bullish and not unfilled_bearish:
        parts.append("✅ Todos os FVGs foram preenchidos - mercado equilibrado")
    
    return " | ".join(parts) if parts else "Sem FVGs significativos identificados"
