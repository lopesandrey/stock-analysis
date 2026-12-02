"""
Liquidity Analysis - Liquidity Zones, Stop Hunt, Liquidity Sweep

Identifies zones where orders (stops) accumulate and detects
liquidity sweeps (stop hunts).
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class LiquidityZone:
    """Represents a liquidity zone."""
    price: float
    type: str  # "ABOVE" or "BELOW"
    strength: str  # "STRONG", "MEDIUM", "WEAK"
    touches: int
    last_touch_index: int


@dataclass
class StopHunt:
    """Represents a detected stop hunt event."""
    direction: str  # "BULLISH" or "BEARISH"
    swept_level: float
    rejection_price: float
    candle_index: int
    strength: str


def find_equal_highs_lows(highs: np.ndarray, lows: np.ndarray, 
                          tolerance_pct: float = 0.005) -> Tuple[List[Dict], List[Dict]]:
    """
    Finds levels where multiple highs or lows are approximately equal.
    These levels accumulate stop-loss orders.
    
    Args:
        highs: Array of highs
        lows: Array of lows
        tolerance_pct: Percentage tolerance for considering levels equal
    
    Returns:
        Tuple (equal_highs, equal_lows)
    """
    equal_highs: List[Dict] = []
    equal_lows: List[Dict] = []
    
    if len(highs) < 10:
        return equal_highs, equal_lows
    
    # Group equal highs
    processed_highs = set()
    for i in range(len(highs)):
        if i in processed_highs:
            continue
        
        level = highs[i]
        tolerance = level * tolerance_pct
        matches = [i]
        
        for j in range(i + 1, len(highs)):
            if abs(highs[j] - level) <= tolerance:
                matches.append(j)
                processed_highs.add(j)
        
        if len(matches) >= 2:  # At least 2 touches
            equal_highs.append({
                "price": round(float(np.mean([highs[m] for m in matches])), 2),
                "touches": len(matches),
                "indices": matches,
                "last_index": max(matches)
            })
    
    # Group equal lows
    processed_lows = set()
    for i in range(len(lows)):
        if i in processed_lows:
            continue
        
        level = lows[i]
        tolerance = level * tolerance_pct
        matches = [i]
        
        for j in range(i + 1, len(lows)):
            if abs(lows[j] - level) <= tolerance:
                matches.append(j)
                processed_lows.add(j)
        
        if len(matches) >= 2:
            equal_lows.append({
                "price": round(float(np.mean([lows[m] for m in matches])), 2),
                "touches": len(matches),
                "indices": matches,
                "last_index": max(matches)
            })
    
    return equal_highs, equal_lows


def identify_liquidity_zones(highs: np.ndarray, lows: np.ndarray,
                              current_price: float,
                              lookback: int = 50) -> Dict:
    """
    Identifies liquidity zones above and below the current price.
    
    Args:
        highs: Array of highs
        lows: Array of lows
        current_price: Current price
        lookback: Analysis period
    
    Returns:
        Dict with liquidity zones
    """
    # Use only the recent period
    highs_subset = highs[-lookback:] if len(highs) > lookback else highs
    lows_subset = lows[-lookback:] if len(lows) > lookback else lows
    
    equal_highs, equal_lows = find_equal_highs_lows(highs_subset, lows_subset)
    
    # Zones above the current price (where buyers have stops)
    zones_above: List[Dict] = []
    for eh in equal_highs:
        if eh["price"] > current_price:
            strength = "STRONG" if eh["touches"] >= 3 else "MEDIUM" if eh["touches"] >= 2 else "WEAK"
            zones_above.append({
                "price": eh["price"],
                "touches": eh["touches"],
                "strength": strength,
                "distance_pct": round(((eh["price"] - current_price) / current_price) * 100, 2)
            })
    
    # Zones below the current price (where sellers have stops)
    zones_below: List[Dict] = []
    for el in equal_lows:
        if el["price"] < current_price:
            strength = "STRONG" if el["touches"] >= 3 else "MEDIUM" if el["touches"] >= 2 else "WEAK"
            zones_below.append({
                "price": el["price"],
                "touches": el["touches"],
                "strength": strength,
                "distance_pct": round(((current_price - el["price"]) / current_price) * 100, 2)
            })
    
    # Sort by distance
    zones_above.sort(key=lambda x: x["distance_pct"])
    zones_below.sort(key=lambda x: x["distance_pct"])
    
    return {
        "zones_above": zones_above[:5],  # Top 5 closest
        "zones_below": zones_below[:5],
        "nearest_above": zones_above[0] if zones_above else None,
        "nearest_below": zones_below[0] if zones_below else None
    }


def detect_stop_hunt(opens: np.ndarray, highs: np.ndarray, lows: np.ndarray,
                     closes: np.ndarray, volumes: np.ndarray,
                     liquidity_zones: Dict,
                     lookback: int = 5) -> Optional[Dict]:
    """
    Detects whether a recent stop hunt (liquidity sweep) occurred.
    
    Criteria for Stop Hunt:
    1. Price broke through a liquidity zone
    2. Volume above the average
    3. Close returned inside the zone (rejection)
    
    Args:
        opens, highs, lows, closes: OHLC arrays
        volumes: Array of volumes
        liquidity_zones: Identified liquidity zones
        lookback: Recent candles to analyze
    
    Returns:
        Dict with the detected stop hunt or None
    """
    if len(closes) < lookback + 10:
        return None
    
    avg_volume = float(np.mean(volumes[-20:-lookback]))
    
    # Analyze the last candles
    for i in range(-lookback, 0):
        candle_open = opens[i]
        candle_high = highs[i]
        candle_low = lows[i]
        candle_close = closes[i]
        candle_volume = volumes[i]
        
        # Bullish Stop Hunt (sweep down followed by reversal)
        zones_below = liquidity_zones.get("zones_below", [])
        for zone in zones_below:
            zone_price = zone["price"]
            
            # Candle pierced the zone but closed above
            if candle_low < zone_price and candle_close > zone_price:
                # Volume confirms
                if candle_volume > avg_volume * 1.2:
                    # Large lower wick (rejection)
                    body = abs(candle_close - candle_open)
                    lower_shadow = min(candle_open, candle_close) - candle_low
                    
                    if lower_shadow > body * 0.5:
                        return {
                            "detected": True,
                            "direction": "BULLISH",
                            "swept_level": zone_price,
                            "rejection_price": candle_close,
                            "candle_index": len(closes) + i,
                            "strength": zone["strength"],
                            "volume_ratio": round(candle_volume / avg_volume, 2),
                            "description": f"Stop Hunt de ALTA: Varreu {zone_price:.2f} e rejeitou"
                        }
        
        # Bearish Stop Hunt (sweep up followed by reversal)
        zones_above = liquidity_zones.get("zones_above", [])
        for zone in zones_above:
            zone_price = zone["price"]
            
            # Candle pierced the zone but closed below
            if candle_high > zone_price and candle_close < zone_price:
                # Volume confirma
                if candle_volume > avg_volume * 1.2:
                    # Large upper wick (rejection)
                    body = abs(candle_close - candle_open)
                    upper_shadow = candle_high - max(candle_open, candle_close)
                    
                    if upper_shadow > body * 0.5:
                        return {
                            "detected": True,
                            "direction": "BEARISH",
                            "swept_level": zone_price,
                            "rejection_price": candle_close,
                            "candle_index": len(closes) + i,
                            "strength": zone["strength"],
                            "volume_ratio": round(candle_volume / avg_volume, 2),
                            "description": f"Stop Hunt de BAIXA: Varreu {zone_price:.2f} e rejeitou"
                        }
    
    return {
        "detected": False,
        "direction": None,
        "swept_level": None,
        "description": "Nenhum stop hunt detectado"
    }


def detect_liquidity_sweep(current_candle: Dict, 
                           liquidity_zones: Dict) -> Dict:
    """
    Checks whether the current candle is sweeping liquidity.
    
    Args:
        current_candle: Dict with OHLC of the current candle
        liquidity_zones: Identified liquidity zones
    
    Returns:
        Dict with sweep analysis
    """
    high = current_candle.get("high", 0)
    low = current_candle.get("low", 0)
    close = current_candle.get("close", 0)
    
    sweeping_above = False
    sweeping_below = False
    swept_zones: List[Dict] = []
    
    # Check whether it is sweeping zones above
    for zone in liquidity_zones.get("zones_above", []):
        if high >= zone["price"]:
            sweeping_above = True
            swept_zones.append({
                "price": zone["price"],
                "type": "ABOVE",
                "rejected": close < zone["price"]
            })
    
    # Check whether it is sweeping zones below
    for zone in liquidity_zones.get("zones_below", []):
        if low <= zone["price"]:
            sweeping_below = True
            swept_zones.append({
                "price": zone["price"],
                "type": "BELOW",
                "rejected": close > zone["price"]
            })
    
    return {
        "is_sweeping": sweeping_above or sweeping_below,
        "sweeping_above": sweeping_above,
        "sweeping_below": sweeping_below,
        "swept_zones": swept_zones
    }


def calculate_liquidity_risk(current_price: float, 
                              liquidity_zones: Dict) -> Dict:
    """
    Evaluates the liquidity risk for entries.
    
    Args:
        current_price: Current price
        liquidity_zones: Liquidity zones
    
    Returns:
        Dict with risk analysis
    """
    nearest_above = liquidity_zones.get("nearest_above")
    nearest_below = liquidity_zones.get("nearest_below")
    
    risk_level = "LOW"
    risk_factors: List[str] = []
    
    # Risk if very close to a liquidity zone
    if nearest_above and nearest_above["distance_pct"] < 2:
        risk_level = "HIGH"
        risk_factors.append(f"Zona de liquidez ACIMA muito próxima ({nearest_above['price']:.2f})")
    
    if nearest_below and nearest_below["distance_pct"] < 2:
        if risk_level != "HIGH":
            risk_level = "MEDIUM"
        risk_factors.append(f"Zona de liquidez ABAIXO muito próxima ({nearest_below['price']:.2f})")
    
    # Risk if between two strong zones
    if (nearest_above and nearest_above["strength"] == "STRONG" and
        nearest_below and nearest_below["strength"] == "STRONG"):
        total_distance = nearest_above["distance_pct"] + nearest_below["distance_pct"]
        if total_distance < 8:
            risk_level = "HIGH"
            risk_factors.append("Preço espremido entre duas zonas fortes")
    
    return {
        "risk_level": risk_level,
        "risk_factors": risk_factors,
        "safe_for_entry": risk_level != "HIGH"
    }


def calculate_liquidity_score(liquidity_zones: Dict, stop_hunt: Optional[Dict],
                               current_price: float, risk_level: str = "LOW") -> int:
    """
    Calculates the score modifier based on the liquidity analysis.
    
    IMPROVED: Penalties significantly increased to reflect
    the real liquidity risks that the AI identifies.
    
    Args:
        liquidity_zones: Identified zones
        stop_hunt: Result of the stop hunt detection
        current_price: Current price
        risk_level: Calculated risk level ("LOW", "MEDIUM", "HIGH")
    
    Returns:
        Score modifier (-25 to +10)
    """
    score = 0
    
    # A detected stop hunt is an opportunity
    if stop_hunt and stop_hunt.get("detected"):
        if stop_hunt["direction"] == "BULLISH":
            score += 8  # Good buying opportunity
        elif stop_hunt["direction"] == "BEARISH":
            score -= 10  # Sign of weakness (increased from -5)
    
    # Proximity to a liquidity zone is a risk
    nearest_above = liquidity_zones.get("nearest_above")
    nearest_below = liquidity_zones.get("nearest_below")
    
    if nearest_above and nearest_above["distance_pct"] < 3:
        score -= 8  # Nearby liquidity resistance (increased from -3)
    
    if nearest_below and nearest_below["distance_pct"] < 3:
        score += 2  # Nearby liquidity support (can be good)
    
    # Bonus if strong zones act as support
    if nearest_below and nearest_below["strength"] == "STRONG" and nearest_below["distance_pct"] < 5:
        score += 3
    
    # NEW: Penalty based on risk_level
    risk_penalties = {
        "LOW": 0,
        "MEDIUM": -5,
        "HIGH": -15  # Severe penalty for high risk
    }
    score += risk_penalties.get(risk_level, 0)
    
    return max(-25, min(10, score))


def analyze_liquidity(opens: np.ndarray, highs: np.ndarray, lows: np.ndarray,
                       closes: np.ndarray, volumes: np.ndarray,
                       lookback: int = 50) -> Dict:
    """
    Main liquidity analysis function.
    
    Args:
        opens, highs, lows, closes: OHLC arrays
        volumes: Array of volumes
        lookback: Analysis period
    
    Returns:
        Dict with complete liquidity analysis
    """
    current_price = float(closes[-1])
    
    # Identify liquidity zones
    liquidity_zones = identify_liquidity_zones(highs, lows, current_price, lookback)
    
    # Detect stop hunt
    stop_hunt = detect_stop_hunt(opens, highs, lows, closes, volumes, 
                                  liquidity_zones, lookback=5)
    
    # Detect sweep on the current candle
    current_candle = {
        "open": float(opens[-1]),
        "high": float(highs[-1]),
        "low": float(lows[-1]),
        "close": float(closes[-1])
    }
    sweep_analysis = detect_liquidity_sweep(current_candle, liquidity_zones)
    
    # Evaluate risk
    risk_analysis = calculate_liquidity_risk(current_price, liquidity_zones)
    
    # Calculate score (now passes risk_level for the increased penalties)
    score_modifier = calculate_liquidity_score(
        liquidity_zones, stop_hunt, current_price,
        risk_level=risk_analysis["risk_level"]
    )
    
    # Generate summary
    user_summary = _generate_liquidity_summary(
        liquidity_zones, stop_hunt, sweep_analysis, risk_analysis, current_price
    )
    
    # Extract zone prices for a simplified response
    zones_above_prices = [z["price"] for z in liquidity_zones.get("zones_above", [])]
    zones_below_prices = [z["price"] for z in liquidity_zones.get("zones_below", [])]
    
    return {
        "zones_above": zones_above_prices,
        "zones_below": zones_below_prices,
        "nearest_above": liquidity_zones.get("nearest_above", {}).get("price") if liquidity_zones.get("nearest_above") else None,
        "nearest_below": liquidity_zones.get("nearest_below", {}).get("price") if liquidity_zones.get("nearest_below") else None,
        "stop_hunt_detected": stop_hunt.get("detected", False) if stop_hunt else False,
        "stop_hunt_direction": stop_hunt.get("direction") if stop_hunt else None,
        "stop_hunt_level": stop_hunt.get("swept_level") if stop_hunt else None,
        "is_sweeping": sweep_analysis["is_sweeping"],
        "risk_level": risk_analysis["risk_level"],
        "risk_factors": risk_analysis["risk_factors"],
        "safe_for_entry": risk_analysis["safe_for_entry"],
        "score_modifier": score_modifier,
        "user_summary": user_summary
    }


def _generate_liquidity_summary(liquidity_zones: Dict, stop_hunt: Optional[Dict],
                                 sweep_analysis: Dict, risk_analysis: Dict,
                                 current_price: float) -> str:
    """
    Generates a plain-language summary for the user.
    """
    parts = []
    
    # Nearby zones
    nearest_above = liquidity_zones.get("nearest_above")
    nearest_below = liquidity_zones.get("nearest_below")
    
    if nearest_above:
        parts.append(f"🔴 Liquidez acima: {nearest_above['price']:.2f} ({nearest_above['distance_pct']:.1f}%)")
    
    if nearest_below:
        parts.append(f"🟢 Liquidez abaixo: {nearest_below['price']:.2f} ({nearest_below['distance_pct']:.1f}%)")
    
    # Stop Hunt
    if stop_hunt and stop_hunt.get("detected"):
        emoji = "🎯" if stop_hunt["direction"] == "BULLISH" else "⚠️"
        parts.append(f"{emoji} STOP HUNT detectado em {stop_hunt['swept_level']:.2f} - {stop_hunt['description']}")
    
    # Active sweep
    if sweep_analysis["is_sweeping"]:
        parts.append("⚡ VARREDURA DE LIQUIDEZ em andamento!")
    
    # Risk
    risk = risk_analysis["risk_level"]
    risk_emoji = {"LOW": "✅", "MEDIUM": "⚠️", "HIGH": "🚫"}.get(risk, "❓")
    parts.append(f"{risk_emoji} Risco de liquidez: {risk}")
    
    if risk_analysis["risk_factors"]:
        for factor in risk_analysis["risk_factors"]:
            parts.append(f"   └─ {factor}")
    
    return " | ".join(parts) if parts else "Sem zonas de liquidez significativas identificadas"
