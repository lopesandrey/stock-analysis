"""
Market Regime Detection - Trending vs Ranging vs Volatile

Detects the current market regime to adjust strategies.
"""

import numpy as np
from typing import Dict, List
from dataclasses import dataclass


@dataclass
class MarketRegime:
    """Represents the current market regime."""
    type: str  # "TRENDING_UP", "TRENDING_DOWN", "RANGING", "VOLATILE"
    strength: str  # "FORTE" (strong), "MODERADO" (moderate), "FRACO" (weak)
    adx: float
    atr_pct: float
    recommended_strategy: str
    position_size_modifier: float


def calculate_atr_percentage(atr: float, current_price: float) -> float:
    """
    Calculates ATR as a percentage of the price.
    
    Args:
        atr: Absolute Average True Range
        current_price: Current price
    
    Returns:
        ATR as a percentage
    """
    if current_price <= 0:
        return 0.0
    return (atr / current_price) * 100


def detect_regime_by_adx(adx: float, plus_di: float, minus_di: float) -> Dict:
    """
    Detects the regime based on ADX and directional indicators.
    
    Args:
        adx: Average Directional Index (0-100)
        plus_di: +DI (Positive Directional Indicator)
        minus_di: -DI (Negative Directional Indicator)
    
    Returns:
        Dict with regime type and strength
    """
    # Determine direction
    if plus_di > minus_di:
        direction = "UP"
    elif minus_di > plus_di:
        direction = "DOWN"
    else:
        direction = "NEUTRAL"
    
    # Determine trend strength
    if adx >= 40:
        strength = "FORTE"
        is_trending = True
    elif adx >= 25:
        strength = "MODERADO"
        is_trending = True
    elif adx >= 20:
        strength = "FRACO"
        is_trending = True
    else:
        strength = "FRACO"
        is_trending = False
    
    return {
        "is_trending": is_trending,
        "direction": direction,
        "strength": strength,
        "adx": adx,
        "di_spread": abs(plus_di - minus_di)
    }


def detect_volatility_regime(atr_pct: float, volatility: float, 
                              bb_width: float) -> Dict:
    """
    Detects the volatility regime.
    
    Args:
        atr_pct: ATR as a percentage of the price
        volatility: Calculated volatility
        bb_width: Width of the Bollinger Bands
    
    Returns:
        Dict with volatility analysis
    """
    # Classify volatility by ATR
    if atr_pct >= 4.0:
        vol_level = "MUITO_ALTA"
        is_volatile = True
    elif atr_pct >= 2.5:
        vol_level = "ALTA"
        is_volatile = True
    elif atr_pct >= 1.5:
        vol_level = "NORMAL"
        is_volatile = False
    else:
        vol_level = "BAIXA"
        is_volatile = False
    
    # Classify squeeze by BB width
    is_squeeze = bb_width < 0.05  # Very tight bands
    
    return {
        "level": vol_level,
        "is_volatile": is_volatile,
        "is_squeeze": is_squeeze,
        "atr_pct": atr_pct,
        "volatility": volatility
    }


def detect_ranging_market(closes: np.ndarray, highs: np.ndarray, 
                           lows: np.ndarray, lookback: int = 20) -> Dict:
    """
    Detects whether the market is in a range (sideways).
    
    Args:
        closes: Array of closing prices
        highs: Array of highs
        lows: Array of lows
        lookback: Analysis period
    
    Returns:
        Dict with range analysis
    """
    if len(closes) < lookback:
        return {
            "is_ranging": False,
            "range_high": 0,
            "range_low": 0,
            "range_size_pct": 0
        }
    
    recent_highs = highs[-lookback:]
    recent_lows = lows[-lookback:]
    recent_closes = closes[-lookback:]
    
    range_high = float(np.max(recent_highs))
    range_low = float(np.min(recent_lows))
    current_price = float(closes[-1])
    
    # Range size as a percentage
    range_size = range_high - range_low
    range_size_pct = (range_size / current_price) * 100 if current_price > 0 else 0
    
    # Count how many times the price touched the extremes
    touch_threshold = range_size * 0.1  # 10% of the range
    
    upper_touches = sum(1 for h in recent_highs if h >= range_high - touch_threshold)
    lower_touches = sum(1 for l in recent_lows if l <= range_low + touch_threshold)
    
    # It is a range if:
    # 1. The range is small (< 15% of the price)
    # 2. There are multiple touches of the extremes
    is_ranging = (range_size_pct < 15 and 
                  upper_touches >= 2 and 
                  lower_touches >= 2)
    
    # Current position in the range (0 = bottom, 100 = top)
    if range_size > 0:
        position_in_range = ((current_price - range_low) / range_size) * 100
    else:
        position_in_range = 50
    
    return {
        "is_ranging": is_ranging,
        "range_high": round(range_high, 2),
        "range_low": round(range_low, 2),
        "range_size_pct": round(range_size_pct, 2),
        "position_in_range": round(position_in_range, 1),
        "upper_touches": upper_touches,
        "lower_touches": lower_touches
    }


def get_recommended_strategy(regime_type: str) -> Dict:
    """
    Returns the recommended strategy for the regime.
    
    Args:
        regime_type: Detected regime type
    
    Returns:
        Dict with strategy and adjustments
    """
    strategies = {
        "TRENDING_UP": {
            "name": "TREND_FOLLOWING",
            "description": "Seguir tendência - comprar pullbacks",
            "position_modifier": 1.0,
            "prefer_direction": "LONG",
            "entry_type": "Pullbacks para suportes dinâmicos (médias móveis)",
            "avoid": "Vender descoberto contra tendência"
        },
        "TRENDING_DOWN": {
            "name": "TREND_FOLLOWING",
            "description": "Seguir tendência ou aguardar",
            "position_modifier": 0.5,  # Reduce position in a downtrend
            "prefer_direction": "SHORT ou CASH",
            "entry_type": "Aguardar reversão ou operar vendido",
            "avoid": "Compras contra tendência"
        },
        "RANGING": {
            "name": "MEAN_REVERSION",
            "description": "Reversão à média - comprar suporte, vender resistência",
            "position_modifier": 0.7,
            "prefer_direction": "BOTH",
            "entry_type": "Extremos do range com confirmação",
            "avoid": "Seguir rompimentos sem confirmação"
        },
        "VOLATILE": {
            "name": "REDUCED_EXPOSURE",
            "description": "Reduzir exposição - aumentar stops",
            "position_modifier": 0.3,  # Reduce substantially in high volatility
            "prefer_direction": "CASH",
            "entry_type": "Aguardar volatilidade diminuir",
            "avoid": "Entradas com stops apertados"
        }
    }
    
    return strategies.get(regime_type, strategies["RANGING"])


def calculate_regime_score_modifier(regime_type: str, structure_alignment: bool) -> int:
    """
    Calculates the score modifier based on the regime.

    VERSION 3.0: Rebalanced for symmetry. Proportional penalties
    to the rewards. Misalignment is a moderate penalty, not a severe one.

    Args:
        regime_type: Current regime type
        structure_alignment: Whether the structure is aligned with the regime

    Returns:
        Score modifier (-15 to +12)
    """
    # Balanced (symmetric) modifiers
    base_modifiers = {
        "TRENDING_UP": 8,
        "TRENDING_DOWN": -8,
        "RANGING": 0,        # sideways is neutral, not a penalty
        "VOLATILE": -10      # real but proportional risk
    }

    modifier = base_modifiers.get(regime_type, 0)

    # Bonus/penalty for structure alignment
    if structure_alignment:
        if regime_type == "TRENDING_UP":
            modifier += 4  # bonus for confluence
        elif regime_type == "TRENDING_DOWN":
            modifier -= 3  # bearish confirmation
    else:
        # Moderate penalty for misalignment
        modifier -= 3

    return max(-15, min(12, modifier))


def analyze_market_regime(adx: float, plus_di: float, minus_di: float,
                          atr: float, current_price: float, volatility: float,
                          bb_width: float, closes: np.ndarray, highs: np.ndarray,
                          lows: np.ndarray, structure_type: str = "RANGING") -> Dict:
    """
    Main market regime analysis function.
    
    Args:
        adx: Current ADX
        plus_di: +DI
        minus_di: -DI
        atr: Current ATR
        current_price: Current price
        volatility: Calculated volatility
        bb_width: Width of the Bollinger Bands
        closes: Array of closing prices
        highs: Array of highs
        lows: Array of lows
        structure_type: Structure type detected by market_structure
    
    Returns:
        Dict with complete regime analysis
    """
    # Calculate ATR percentage
    atr_pct = calculate_atr_percentage(atr, current_price)
    
    # ADX analysis
    adx_analysis = detect_regime_by_adx(adx, plus_di, minus_di)
    
    # Volatility analysis
    vol_analysis = detect_volatility_regime(atr_pct, volatility, bb_width)
    
    # Range analysis
    range_analysis = detect_ranging_market(closes, highs, lows)
    
    # Determine final regime
    if vol_analysis["is_volatile"]:
        regime_type = "VOLATILE"
        strength = "FORTE"
    elif adx_analysis["is_trending"]:
        if adx_analysis["direction"] == "UP":
            regime_type = "TRENDING_UP"
        elif adx_analysis["direction"] == "DOWN":
            regime_type = "TRENDING_DOWN"
        else:
            regime_type = "RANGING"
        strength = adx_analysis["strength"]
    elif range_analysis["is_ranging"]:
        regime_type = "RANGING"
        strength = "MODERADO"
    else:
        regime_type = "RANGING"
        strength = "FRACO"
    
    # Get the recommended strategy
    strategy = get_recommended_strategy(regime_type)
    
    # Check alignment with structure
    structure_alignment = (
        (regime_type == "TRENDING_UP" and structure_type == "BULLISH") or
        (regime_type == "TRENDING_DOWN" and structure_type == "BEARISH") or
        (regime_type == "RANGING" and structure_type == "RANGING")
    )
    
    # Calculate score modifier
    score_modifier = calculate_regime_score_modifier(regime_type, structure_alignment)
    
    # Generate summary for the user
    user_summary = _generate_regime_summary(
        regime_type, strength, adx, atr_pct, 
        strategy, structure_alignment, range_analysis
    )
    
    return {
        "type": regime_type,
        "strength": strength,
        "adx": round(adx, 1),
        "atr_pct": round(atr_pct, 2),
        "is_volatile": vol_analysis["is_volatile"],
        "is_squeeze": vol_analysis["is_squeeze"],
        "is_ranging": range_analysis["is_ranging"],
        "range_info": {
            "high": range_analysis["range_high"],
            "low": range_analysis["range_low"],
            "position": range_analysis.get("position_in_range", 50)
        },
        "strategy": {
            "name": strategy["name"],
            "description": strategy["description"],
            "prefer_direction": strategy["prefer_direction"],
            "entry_type": strategy["entry_type"],
            "avoid": strategy["avoid"]
        },
        "position_size_modifier": strategy["position_modifier"],
        "structure_alignment": structure_alignment,
        "score_modifier": score_modifier,
        "user_summary": user_summary
    }


def _generate_regime_summary(regime_type: str, strength: str, adx: float,
                              atr_pct: float, strategy: Dict,
                              structure_alignment: bool,
                              range_analysis: Dict) -> str:
    """
    Generates a plain-language summary for the user.
    """
    regime_names = {
        "TRENDING_UP": "TENDÊNCIA DE ALTA",
        "TRENDING_DOWN": "TENDÊNCIA DE BAIXA",
        "RANGING": "MERCADO LATERAL",
        "VOLATILE": "ALTA VOLATILIDADE"
    }
    
    regime_emojis = {
        "TRENDING_UP": "📈",
        "TRENDING_DOWN": "📉",
        "RANGING": "↔️",
        "VOLATILE": "⚡"
    }
    
    emoji = regime_emojis.get(regime_type, "📊")
    regime_name = regime_names.get(regime_type, "Indefinido")
    
    parts = [f"{emoji} Regime: {regime_name} ({strength})"]
    parts.append(f"ADX: {adx:.1f} | ATR: {atr_pct:.1f}%")
    
    # Strategy
    parts.append(f"💡 {strategy['description']}")
    
    # Alignment
    if structure_alignment:
        parts.append("✅ Estrutura alinhada com regime")
    else:
        parts.append("⚠️ Estrutura diverge do regime - cautela")
    
    # Range info if applicable
    if regime_type == "RANGING" and range_analysis["is_ranging"]:
        pos = range_analysis.get("position_in_range", 50)
        if pos < 20:
            parts.append(f"🟢 Próximo ao fundo do range ({range_analysis['range_low']:.2f})")
        elif pos > 80:
            parts.append(f"🔴 Próximo ao topo do range ({range_analysis['range_high']:.2f})")
    
    return " | ".join(parts)
