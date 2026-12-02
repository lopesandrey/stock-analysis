"""
Market Structure Analysis - HH/HL/LH/LL, BOS, CHOCH

Market structure analysis to identify trends and reversals.
Based on Smart Money / ICT concepts.
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class SwingPoint:
    """Represents a swing point (pivot)."""
    index: int
    price: float
    type: str  # "HIGH" or "LOW"
    structure: Optional[str] = None  # "HH", "LH", "HL", "LL"


@dataclass
class StructureBreak:
    """Represents a structure break."""
    type: str  # "BOS" or "CHOCH"
    direction: str  # "BULLISH" or "BEARISH"
    level: float
    index: int


def identify_swing_points(highs: np.ndarray, lows: np.ndarray, 
                          lookback: int = 5) -> Tuple[List[SwingPoint], List[SwingPoint]]:
    """
    Identifies swing highs and swing lows.
    
    A swing high is a high with lower highs on both sides.
    A swing low is a low with higher lows on both sides.
    
    Args:
        highs: Array of highs
        lows: Array of lows
        lookback: Number of bars on each side
    
    Returns:
        Tuple (swing_highs, swing_lows)
    """
    swing_highs: List[SwingPoint] = []
    swing_lows: List[SwingPoint] = []
    
    if len(highs) < lookback * 2 + 1:
        return swing_highs, swing_lows
    
    for i in range(lookback, len(highs) - lookback):
        # Swing High
        is_swing_high = True
        for j in range(i - lookback, i + lookback + 1):
            if j != i and highs[j] >= highs[i]:
                is_swing_high = False
                break
        
        if is_swing_high:
            swing_highs.append(SwingPoint(
                index=i,
                price=float(highs[i]),
                type="HIGH"
            ))
        
        # Swing Low
        is_swing_low = True
        for j in range(i - lookback, i + lookback + 1):
            if j != i and lows[j] <= lows[i]:
                is_swing_low = False
                break
        
        if is_swing_low:
            swing_lows.append(SwingPoint(
                index=i,
                price=float(lows[i]),
                type="LOW"
            ))
    
    return swing_highs, swing_lows


def classify_swing_structure(swing_highs: List[SwingPoint], 
                              swing_lows: List[SwingPoint]) -> Tuple[List[SwingPoint], List[SwingPoint]]:
    """
    Classifies each swing point as HH, LH, HL or LL.
    
    Args:
        swing_highs: List of swing highs
        swing_lows: List of swing lows
    
    Returns:
        Lists updated with the structure classification
    """
    # Classify swing highs
    for i in range(1, len(swing_highs)):
        if swing_highs[i].price > swing_highs[i-1].price:
            swing_highs[i].structure = "HH"  # Higher High
        else:
            swing_highs[i].structure = "LH"  # Lower High
    
    if len(swing_highs) > 0:
        swing_highs[0].structure = "HH"  # First point has no reference
    
    # Classify swing lows
    for i in range(1, len(swing_lows)):
        if swing_lows[i].price > swing_lows[i-1].price:
            swing_lows[i].structure = "HL"  # Higher Low
        else:
            swing_lows[i].structure = "LL"  # Lower Low
    
    if len(swing_lows) > 0:
        swing_lows[0].structure = "HL"  # First point has no reference
    
    return swing_highs, swing_lows


def determine_market_structure(swing_highs: List[SwingPoint], 
                                swing_lows: List[SwingPoint]) -> str:
    """
    Determines the overall market structure.
    
    Args:
        swing_highs: List of classified swing highs
        swing_lows: List of classified swing lows
    
    Returns:
        "BULLISH", "BEARISH" or "RANGING"
    """
    if len(swing_highs) < 2 or len(swing_lows) < 2:
        return "RANGING"
    
    # Count the last 4 swings of each type
    recent_highs = swing_highs[-4:] if len(swing_highs) >= 4 else swing_highs
    recent_lows = swing_lows[-4:] if len(swing_lows) >= 4 else swing_lows
    
    hh_count = sum(1 for sh in recent_highs if sh.structure == "HH")
    lh_count = sum(1 for sh in recent_highs if sh.structure == "LH")
    hl_count = sum(1 for sl in recent_lows if sl.structure == "HL")
    ll_count = sum(1 for sl in recent_lows if sl.structure == "LL")
    
    bullish_score = hh_count + hl_count
    bearish_score = lh_count + ll_count
    
    if bullish_score >= bearish_score + 2:
        return "BULLISH"
    elif bearish_score >= bullish_score + 2:
        return "BEARISH"
    else:
        return "RANGING"


def detect_bos_choch(swing_highs: List[SwingPoint], swing_lows: List[SwingPoint],
                     current_price: float, structure_type: str) -> Optional[StructureBreak]:
    """
    Detects Break of Structure (BOS) and Change of Character (CHOCH).
    
    BOS: Break in the direction of the current trend
    CHOCH: First break against the trend (possible reversal)
    
    Args:
        swing_highs: List of swing highs
        swing_lows: List of swing lows
        current_price: Current price
        structure_type: Current structure ("BULLISH", "BEARISH", "RANGING")
    
    Returns:
        StructureBreak or None
    """
    if len(swing_highs) < 2 or len(swing_lows) < 2:
        return None
    
    last_high = swing_highs[-1]
    prev_high = swing_highs[-2]
    last_low = swing_lows[-1]
    prev_low = swing_lows[-2]
    
    # In an UPTREND
    if structure_type == "BULLISH":
        # BOS: Price breaks above the last HH
        if current_price > last_high.price and last_high.structure == "HH":
            return StructureBreak(
                type="BOS",
                direction="BULLISH",
                level=last_high.price,
                index=last_high.index
            )
        
        # CHOCH: Price breaks below the last HL (first sign of reversal)
        if current_price < last_low.price and last_low.structure == "HL":
            return StructureBreak(
                type="CHOCH",
                direction="BEARISH",
                level=last_low.price,
                index=last_low.index
            )
    
    # In a DOWNTREND
    elif structure_type == "BEARISH":
        # BOS: Price breaks below the last LL
        if current_price < last_low.price and last_low.structure == "LL":
            return StructureBreak(
                type="BOS",
                direction="BEARISH",
                level=last_low.price,
                index=last_low.index
            )
        
        # CHOCH: Price breaks above the last LH (first sign of reversal)
        if current_price > last_high.price and last_high.structure == "LH":
            return StructureBreak(
                type="CHOCH",
                direction="BULLISH",
                level=last_high.price,
                index=last_high.index
            )
    
    # In RANGING
    else:
        # In a range, any significant break can be a BOS
        range_high = max(last_high.price, prev_high.price)
        range_low = min(last_low.price, prev_low.price)
        
        if current_price > range_high:
            return StructureBreak(
                type="BOS",
                direction="BULLISH",
                level=range_high,
                index=last_high.index
            )
        elif current_price < range_low:
            return StructureBreak(
                type="BOS",
                direction="BEARISH",
                level=range_low,
                index=last_low.index
            )
    
    return None


def get_key_levels(swing_highs: List[SwingPoint], 
                   swing_lows: List[SwingPoint]) -> Dict[str, float]:
    """
    Gets the most recent key levels of the structure.
    
    Args:
        swing_highs: List of swing highs
        swing_lows: List of swing lows
    
    Returns:
        Dict with important levels
    """
    levels: Dict[str, float] = {}
    
    if swing_highs:
        levels["last_swing_high"] = swing_highs[-1].price
        if len(swing_highs) >= 2:
            levels["prev_swing_high"] = swing_highs[-2].price
    
    if swing_lows:
        levels["last_swing_low"] = swing_lows[-1].price
        if len(swing_lows) >= 2:
            levels["prev_swing_low"] = swing_lows[-2].price
    
    return levels


def calculate_structure_score(structure_type: str, structure_break: Optional[StructureBreak],
                               current_price: float, last_swing_low: float,
                               last_swing_high: float) -> int:
    """
    Calculates the score modifier based on the market structure.
    
    Args:
        structure_type: Current structure type
        structure_break: Detected structure break
        current_price: Current price
        last_swing_low: Last swing low
        last_swing_high: Last swing high
    
    Returns:
        Score modifier (-10 to +10)
    """
    score = 0
    
    # Structure aligned with trend
    if structure_type == "BULLISH":
        score += 5
        # Bonus if price is near the last HL (buy zone)
        if last_swing_low > 0:
            distance_to_hl = (current_price - last_swing_low) / last_swing_low * 100
            if 0 < distance_to_hl < 3:  # Near the HL
                score += 3
    
    elif structure_type == "BEARISH":
        score -= 5
        # Extra penalty if near highs
        if last_swing_high > 0:
            distance_to_lh = (last_swing_high - current_price) / current_price * 100
            if 0 < distance_to_lh < 3:  # Near the LH
                score -= 3
    
    # BOS increases conviction
    if structure_break:
        if structure_break.type == "BOS":
            if structure_break.direction == "BULLISH":
                score += 5
            else:
                score -= 5
        
        # CHOCH indicates a possible reversal
        elif structure_break.type == "CHOCH":
            if structure_break.direction == "BULLISH":
                score += 7  # Reversal to the upside is an opportunity
            else:
                score -= 7  # Reversal to the downside is a risk
    
    return max(-10, min(10, score))


def analyze_market_structure(highs: np.ndarray, lows: np.ndarray, 
                              closes: np.ndarray, lookback: int = 5) -> Dict:
    """
    Main market structure analysis function.
    
    Args:
        highs: Array of highs
        lows: Array of lows
        closes: Array of closing prices
        lookback: Period for swing identification
    
    Returns:
        Dict with complete structure analysis
    """
    current_price = float(closes[-1])
    
    # Identify swing points
    swing_highs, swing_lows = identify_swing_points(highs, lows, lookback)
    
    # Classify structure
    swing_highs, swing_lows = classify_swing_structure(swing_highs, swing_lows)
    
    # Determine structure type
    structure_type = determine_market_structure(swing_highs, swing_lows)
    
    # Detect BOS/CHOCH
    structure_break = detect_bos_choch(swing_highs, swing_lows, current_price, structure_type)
    
    # Get key levels
    key_levels = get_key_levels(swing_highs, swing_lows)
    
    # Calculate score
    last_swing_low = key_levels.get("last_swing_low", 0)
    last_swing_high = key_levels.get("last_swing_high", 0)
    
    score_modifier = calculate_structure_score(
        structure_type, structure_break, current_price,
        last_swing_low, last_swing_high
    )
    
    # Build the latest structure sequence
    recent_structure: List[str] = []
    
    # Combine and sort swings by index
    all_swings = [(sh.index, sh.structure, "HIGH") for sh in swing_highs[-4:]] + \
                 [(sl.index, sl.structure, "LOW") for sl in swing_lows[-4:]]
    all_swings.sort(key=lambda x: x[0])
    
    for idx, struct, swing_type in all_swings[-6:]:
        if struct:
            recent_structure.append(struct)
    
    # Generate summary for the user
    user_summary = _generate_structure_summary(
        structure_type, structure_break, recent_structure, key_levels, current_price
    )
    
    return {
        "structure_type": structure_type,
        "recent_structure": recent_structure,
        "bos_detected": structure_break is not None and structure_break.type == "BOS",
        "choch_detected": structure_break is not None and structure_break.type == "CHOCH",
        "break_direction": structure_break.direction if structure_break else None,
        "break_level": structure_break.level if structure_break else None,
        "key_levels": key_levels,
        "score_modifier": score_modifier,
        "swing_count": {
            "highs": len(swing_highs),
            "lows": len(swing_lows)
        },
        "user_summary": user_summary
    }


def _generate_structure_summary(structure_type: str, structure_break: Optional[StructureBreak],
                                 recent_structure: List[str], key_levels: Dict,
                                 current_price: float) -> str:
    """
    Generates a plain-language summary for the user.
    """
    summaries = {
        "BULLISH": "Estrutura de ALTA",
        "BEARISH": "Estrutura de BAIXA", 
        "RANGING": "Mercado LATERAL"
    }
    
    summary_parts = [summaries.get(structure_type, "Estrutura indefinida")]
    
    # Add recent sequence
    if recent_structure:
        summary_parts.append(f"({' → '.join(recent_structure[-4:])})")
    
    # Add BOS/CHOCH information
    if structure_break:
        if structure_break.type == "BOS":
            summary_parts.append(f"- BOS {'altista' if structure_break.direction == 'BULLISH' else 'baixista'} em {structure_break.level:.2f}")
        elif structure_break.type == "CHOCH":
            summary_parts.append(f"⚠️ CHOCH detectado - possível reversão {'para alta' if structure_break.direction == 'BULLISH' else 'para baixa'}")
    
    # Add key levels
    last_high = key_levels.get("last_swing_high")
    last_low = key_levels.get("last_swing_low")
    
    if structure_type == "BULLISH" and last_low:
        distance = (current_price - last_low) / last_low * 100
        if distance < 5:
            summary_parts.append(f"✅ Próximo ao último HL ({last_low:.2f}) - zona de interesse para compra")
    
    elif structure_type == "BEARISH" and last_high:
        distance = (last_high - current_price) / current_price * 100
        if distance < 5:
            summary_parts.append(f"⚠️ Próximo ao último LH ({last_high:.2f}) - zona de risco")
    
    return " | ".join(summary_parts)
