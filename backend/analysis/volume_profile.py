"""
Volume Profile Analysis - POC, VAH, VAL

Volume distribution analysis by price level.
Identifies POC (Point of Control), Value Area High/Low.
"""

import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass


@dataclass
class VolumeNode:
    """Represents a volume node (HVN or LVN)."""
    price_level: float
    volume: float
    type: str  # "HVN" or "LVN"


def calculate_volume_profile(closes: np.ndarray, highs: np.ndarray, 
                              lows: np.ndarray, volumes: np.ndarray,
                              num_bins: int = 30) -> Dict:
    """
    Calculates the volume profile by price level.
    
    Args:
        closes: Array of closing prices
        highs: Array of highs
        lows: Array of lows
        volumes: Array of volumes
        num_bins: Number of price levels
    
    Returns:
        Dict with volume distribution
    """
    if len(closes) < 20:
        return {
            "bins": [],
            "volumes": [],
            "poc_price": 0,
            "poc_volume": 0
        }
    
    # Price range
    price_high = float(np.max(highs))
    price_low = float(np.min(lows))
    
    if price_high <= price_low:
        return {
            "bins": [],
            "volumes": [],
            "poc_price": float(closes[-1]),
            "poc_volume": 0
        }
    
    # Create price bins
    bin_size = (price_high - price_low) / num_bins
    bins = [price_low + i * bin_size for i in range(num_bins + 1)]
    bin_volumes = [0.0] * num_bins
    
    # Distribute volume across bins
    # For each candle, distribute the volume across the bins it touched
    for i in range(len(closes)):
        candle_high = highs[i]
        candle_low = lows[i]
        candle_volume = volumes[i]
        
        # Find the bins the candle touched
        for j in range(num_bins):
            bin_low = bins[j]
            bin_high = bins[j + 1]
            
            # Check whether the candle intersects the bin
            if candle_low <= bin_high and candle_high >= bin_low:
                # Calculate the overlap proportion
                overlap_low = max(candle_low, bin_low)
                overlap_high = min(candle_high, bin_high)
                candle_range = candle_high - candle_low
                
                if candle_range > 0:
                    overlap_pct = (overlap_high - overlap_low) / candle_range
                else:
                    overlap_pct = 1.0
                
                bin_volumes[j] += candle_volume * overlap_pct
    
    # Find POC (bin with the highest volume)
    max_volume_idx = np.argmax(bin_volumes)
    poc_price = (bins[max_volume_idx] + bins[max_volume_idx + 1]) / 2
    poc_volume = bin_volumes[max_volume_idx]
    
    return {
        "bins": [(bins[i], bins[i+1]) for i in range(num_bins)],
        "volumes": bin_volumes,
        "poc_price": round(poc_price, 2),
        "poc_volume": poc_volume,
        "bin_size": round(bin_size, 4)
    }


def calculate_value_area(profile: Dict, value_area_pct: float = 0.70) -> Dict:
    """
    Calculates the Value Area (area where 70% of the volume was traded).
    
    Args:
        profile: Volume profile result
        value_area_pct: Volume percentage for the value area
    
    Returns:
        Dict with VAH (Value Area High) and VAL (Value Area Low)
    """
    bins = profile.get("bins", [])
    volumes = profile.get("volumes", [])
    
    if not bins or not volumes:
        return {
            "vah": 0,
            "val": 0,
            "poc": profile.get("poc_price", 0)
        }
    
    total_volume = sum(volumes)
    target_volume = total_volume * value_area_pct
    
    # Find the index of the POC
    poc_idx = np.argmax(volumes)
    
    # Expand outward from the POC until the target volume is reached
    accumulated_volume = volumes[poc_idx]
    left_idx = poc_idx
    right_idx = poc_idx
    
    while accumulated_volume < target_volume and (left_idx > 0 or right_idx < len(volumes) - 1):
        # Check which side adds more volume
        left_vol = volumes[left_idx - 1] if left_idx > 0 else 0
        right_vol = volumes[right_idx + 1] if right_idx < len(volumes) - 1 else 0
        
        if left_vol >= right_vol and left_idx > 0:
            left_idx -= 1
            accumulated_volume += left_vol
        elif right_idx < len(volumes) - 1:
            right_idx += 1
            accumulated_volume += right_vol
        elif left_idx > 0:
            left_idx -= 1
            accumulated_volume += left_vol
        else:
            break
    
    # VAL is the lowest price of the value area
    val = bins[left_idx][0] if bins else 0
    
    # VAH is the highest price of the value area
    vah = bins[right_idx][1] if bins else 0
    
    return {
        "vah": round(vah, 2),
        "val": round(val, 2),
        "poc": profile.get("poc_price", 0),
        "value_area_volume_pct": round((accumulated_volume / total_volume) * 100, 1) if total_volume > 0 else 0
    }


def identify_volume_nodes(profile: Dict, threshold_pct: float = 0.15) -> Dict:
    """
    Identifies High Volume Nodes (HVN) and Low Volume Nodes (LVN).
    
    HVN: Congestion zones (high volume)
    LVN: Fast-rejection zones (low volume)
    
    Args:
        profile: Volume profile result
        threshold_pct: Percentage used to define high/low volume
    
    Returns:
        Dict with HVNs and LVNs
    """
    bins = profile.get("bins", [])
    volumes = profile.get("volumes", [])
    
    if not bins or not volumes:
        return {"hvn": [], "lvn": []}
    
    avg_volume = np.mean(volumes)
    
    hvn: List[Dict] = []
    lvn: List[Dict] = []
    
    high_threshold = avg_volume * (1 + threshold_pct)
    low_threshold = avg_volume * (1 - threshold_pct)
    
    for i, vol in enumerate(volumes):
        price_level = (bins[i][0] + bins[i][1]) / 2
        
        if vol >= high_threshold:
            hvn.append({
                "price": round(price_level, 2),
                "volume": vol,
                "relative_volume": round(vol / avg_volume, 2)
            })
        elif vol <= low_threshold and vol > 0:
            lvn.append({
                "price": round(price_level, 2),
                "volume": vol,
                "relative_volume": round(vol / avg_volume, 2)
            })
    
    return {
        "hvn": hvn,
        "lvn": lvn
    }


def analyze_price_vs_profile(current_price: float, poc: float, 
                              vah: float, val: float) -> Dict:
    """
    Analyzes the price position relative to the volume profile.
    
    Args:
        current_price: Current price
        poc: Point of Control
        vah: Value Area High
        val: Value Area Low
    
    Returns:
        Dict with analysis
    """
    if poc == 0:
        return {
            "position": "UNKNOWN",
            "in_value_area": False,
            "distance_to_poc_pct": 0
        }
    
    # Position relative to the POC
    if current_price > poc:
        position_vs_poc = "ABOVE"
    elif current_price < poc:
        position_vs_poc = "BELOW"
    else:
        position_vs_poc = "AT_POC"
    
    # Inside the value area?
    in_value_area = val <= current_price <= vah
    
    # Distance to the POC
    distance_to_poc_pct = ((current_price - poc) / poc) * 100 if poc > 0 else 0
    
    # Overall position
    if current_price > vah:
        position = "ABOVE_VALUE_AREA"
        bias = "BULLISH"
    elif current_price < val:
        position = "BELOW_VALUE_AREA"
        bias = "BEARISH"
    elif current_price > poc:
        position = "UPPER_VALUE_AREA"
        bias = "SLIGHTLY_BULLISH"
    elif current_price < poc:
        position = "LOWER_VALUE_AREA"
        bias = "SLIGHTLY_BEARISH"
    else:
        position = "AT_POC"
        bias = "NEUTRAL"
    
    return {
        "position": position,
        "position_vs_poc": position_vs_poc,
        "in_value_area": in_value_area,
        "bias": bias,
        "distance_to_poc_pct": round(distance_to_poc_pct, 2),
        "distance_to_vah_pct": round(((vah - current_price) / current_price) * 100, 2) if current_price > 0 else 0,
        "distance_to_val_pct": round(((current_price - val) / current_price) * 100, 2) if current_price > 0 else 0
    }


def calculate_volume_profile_score(price_analysis: Dict, nodes: Dict, 
                                    current_price: float) -> int:
    """
    Calculates the score modifier based on the volume profile.
    
    Args:
        price_analysis: Price position analysis
        nodes: Identified HVNs and LVNs
        current_price: Current price
    
    Returns:
        Score modifier (-5 to +5)
    """
    score = 0
    
    # Position vs value area
    position = price_analysis.get("position", "")
    
    if position == "LOWER_VALUE_AREA":
        score += 3  # Good for buying - below the POC but inside the value area
    elif position == "BELOW_VALUE_AREA":
        score += 5  # Potential return to the value area
    elif position == "UPPER_VALUE_AREA":
        score -= 2  # Above the POC, less room to the upside
    elif position == "ABOVE_VALUE_AREA":
        score -= 4  # Above the value area - risk
    
    # Proximity to HVN (strong support/resistance)
    hvn_list = nodes.get("hvn", [])
    for hvn in hvn_list:
        distance_pct = abs((current_price - hvn["price"]) / current_price) * 100
        if distance_pct < 2:
            # Near an HVN - decision zone
            if current_price > hvn["price"]:
                score += 2  # HVN acting as support
            else:
                score -= 1  # HVN acting as resistance
    
    # Proximity to LVN (fast-passage zone)
    lvn_list = nodes.get("lvn", [])
    for lvn in lvn_list:
        distance_pct = abs((current_price - lvn["price"]) / current_price) * 100
        if distance_pct < 2:
            # In a low-volume zone - fast move expected
            # Neutral, but indicates volatility
            pass
    
    return max(-5, min(5, score))


def analyze_volume_profile(closes: np.ndarray, highs: np.ndarray, 
                            lows: np.ndarray, volumes: np.ndarray,
                            lookback: int = 50) -> Dict:
    """
    Main volume profile analysis function.
    
    Args:
        closes: Array of closing prices
        highs: Array of highs
        lows: Array of lows
        volumes: Array of volumes
        lookback: Analysis period
    
    Returns:
        Dict with the complete volume profile analysis
    """
    # Use only the last N candles
    closes_subset = closes[-lookback:] if len(closes) > lookback else closes
    highs_subset = highs[-lookback:] if len(highs) > lookback else highs
    lows_subset = lows[-lookback:] if len(lows) > lookback else lows
    volumes_subset = volumes[-lookback:] if len(volumes) > lookback else volumes
    
    current_price = float(closes[-1])
    
    # Calculate volume profile
    profile = calculate_volume_profile(closes_subset, highs_subset, 
                                        lows_subset, volumes_subset)
    
    # Calculate value area
    value_area = calculate_value_area(profile)
    
    # Identify nodes
    nodes = identify_volume_nodes(profile)
    
    # Analyze price position
    price_analysis = analyze_price_vs_profile(
        current_price,
        value_area["poc"],
        value_area["vah"],
        value_area["val"]
    )
    
    # Calculate score
    score_modifier = calculate_volume_profile_score(price_analysis, nodes, current_price)
    
    # Generate summary
    user_summary = _generate_profile_summary(
        value_area, price_analysis, nodes, current_price
    )
    
    return {
        "poc": value_area["poc"],
        "vah": value_area["vah"],
        "val": value_area["val"],
        "price_position": price_analysis["position"],
        "price_vs_poc": price_analysis["position_vs_poc"],
        "in_value_area": price_analysis["in_value_area"],
        "bias": price_analysis["bias"],
        "distance_to_poc_pct": price_analysis["distance_to_poc_pct"],
        "hvn_count": len(nodes["hvn"]),
        "lvn_count": len(nodes["lvn"]),
        "nearest_hvn": nodes["hvn"][0]["price"] if nodes["hvn"] else None,
        "nearest_lvn": nodes["lvn"][0]["price"] if nodes["lvn"] else None,
        "score_modifier": score_modifier,
        "user_summary": user_summary
    }


def _generate_profile_summary(value_area: Dict, price_analysis: Dict,
                               nodes: Dict, current_price: float) -> str:
    """
    Generates a plain-language summary for the user.
    """
    poc = value_area["poc"]
    vah = value_area["vah"]
    val = value_area["val"]
    
    position = price_analysis["position"]
    bias = price_analysis["bias"]
    
    parts = []
    
    # Main levels
    parts.append(f"POC: {poc:.2f} | VAH: {vah:.2f} | VAL: {val:.2f}")
    
    # Price position
    position_descriptions = {
        "ABOVE_VALUE_AREA": f"🔴 Preço ACIMA da área de valor - possível retorno ao POC",
        "UPPER_VALUE_AREA": f"Preço na parte SUPERIOR da área de valor",
        "AT_POC": f"⚪ Preço no POC - zona de maior liquidez",
        "LOWER_VALUE_AREA": f"🟢 Preço na parte INFERIOR da área de valor - zona de interesse",
        "BELOW_VALUE_AREA": f"🟢 Preço ABAIXO da área de valor - potencial de retorno"
    }
    
    parts.append(position_descriptions.get(position, f"Posição: {position}"))
    
    # HVN as support/resistance
    hvn_list = nodes.get("hvn", [])
    if hvn_list:
        nearest_hvn = min(hvn_list, key=lambda x: abs(x["price"] - current_price))
        if current_price > nearest_hvn["price"]:
            parts.append(f"📊 HVN em {nearest_hvn['price']:.2f} atuando como suporte")
        else:
            parts.append(f"📊 HVN em {nearest_hvn['price']:.2f} atuando como resistência")
    
    return " | ".join(parts)
