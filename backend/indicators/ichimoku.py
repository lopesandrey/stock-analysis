"""
Ichimoku Kinko Hyo - Complete Technical Analysis System

Developed by Goichi Hosoda, Japanese journalist, after 30 years of research.
Published in 1968. Widely used in Japan and globally by institutional traders.

Components:
- Tenkan-sen (Conversion Line): (High 9 + Low 9) / 2
- Kijun-sen (Base Line): (High 26 + Low 26) / 2
- Senkou Span A: (Tenkan + Kijun) / 2, projected 26 periods ahead
- Senkou Span B: (High 52 + Low 52) / 2, projected 26 periods ahead
- Chikou Span: Current close, plotted 26 periods back
- Kumo (Cloud): Area between Senkou A and B
"""

import numpy as np
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class IchimokuComponents:
    """Calculated Ichimoku components."""
    tenkan_sen: float
    kijun_sen: float
    senkou_span_a: float
    senkou_span_b: float
    chikou_span: float
    kumo_top: float
    kumo_bottom: float
    kumo_future_top: float
    kumo_future_bottom: float


@dataclass
class IchimokuSignals:
    """Ichimoku signals."""
    tk_cross: str  # "BULLISH", "BEARISH", "NONE"
    price_vs_kumo: str  # "ABOVE", "BELOW", "INSIDE"
    chikou_confirmation: bool
    kumo_future_color: str  # "GREEN", "RED"
    kumo_twist: bool
    overall_signal: str  # "STRONG_BULLISH", "BULLISH", "NEUTRAL", "BEARISH", "STRONG_BEARISH"


def _calculate_donchian_middle(highs: np.ndarray, lows: np.ndarray, period: int) -> float:
    """
    Calculate Donchian middle line (used in all Ichimoku components).
    
    Args:
        highs: Array of highs
        lows: Array of lows
        period: Calculation period
    
    Returns:
        Middle value: (Period Max + Period Min) / 2
    """
    if len(highs) < period or len(lows) < period:
        return 0.0
    
    period_high = float(np.max(highs[-period:]))
    period_low = float(np.min(lows[-period:]))
    
    return (period_high + period_low) / 2


def _calculate_donchian_middle_series(highs: np.ndarray, lows: np.ndarray,
                                       period: int) -> np.ndarray:
    """
    Calculate Donchian middle line series.
    
    Args:
        highs: Array of highs
        lows: Array of lows
        period: Calculation period
    
    Returns:
        Array with middle values
    """
    result = np.zeros(len(highs))
    
    for i in range(period - 1, len(highs)):
        period_high = np.max(highs[i - period + 1:i + 1])
        period_low = np.min(lows[i - period + 1:i + 1])
        result[i] = (period_high + period_low) / 2
    
    return result


def calculate_ichimoku(highs: np.ndarray, lows: np.ndarray, closes: np.ndarray,
                       tenkan_period: int = 9, kijun_period: int = 26,
                       senkou_period: int = 52) -> IchimokuComponents:
    """
    Calculate all Ichimoku Kinko Hyo components.
    
    Args:
        highs: Array of highs
        lows: Array of lows
        closes: Array of closes
        tenkan_period: Tenkan-sen period (default: 9)
        kijun_period: Kijun-sen period (default: 26)
        senkou_period: Senkou Span B period (default: 52)
    
    Returns:
        IchimokuComponents with all values
    """
    if len(highs) < senkou_period:
        return IchimokuComponents(
            tenkan_sen=0, kijun_sen=0, senkou_span_a=0, senkou_span_b=0,
            chikou_span=0, kumo_top=0, kumo_bottom=0,
            kumo_future_top=0, kumo_future_bottom=0
        )
    
    # Tenkan-sen (Conversion Line) - short period
    tenkan_sen = _calculate_donchian_middle(highs, lows, tenkan_period)
    
    # Kijun-sen (Base Line) - medium period
    kijun_sen = _calculate_donchian_middle(highs, lows, kijun_period)
    
    # Senkou Span A (projected 26 periods ahead)
    # Based on the current Tenkan and Kijun values
    senkou_span_a = (tenkan_sen + kijun_sen) / 2
    
    # Senkou Span B (projected 26 periods ahead)
    senkou_span_b = _calculate_donchian_middle(highs, lows, senkou_period)
    
    # Chikou Span - current close (plotted 26 periods back)
    chikou_span = float(closes[-1])
    
    # Current Kumo (based on values from 26 periods ago)
    # We need to calculate what Senkou A and B were 26 periods ago
    if len(highs) >= kijun_period + kijun_period:
        # Tenkan and Kijun from 26 periods ago
        tenkan_26_ago = _calculate_donchian_middle(
            highs[:-kijun_period], lows[:-kijun_period], tenkan_period
        )
        kijun_26_ago = _calculate_donchian_middle(
            highs[:-kijun_period], lows[:-kijun_period], kijun_period
        )
        kumo_span_a = (tenkan_26_ago + kijun_26_ago) / 2
        kumo_span_b = _calculate_donchian_middle(
            highs[:-kijun_period], lows[:-kijun_period], senkou_period
        )
    else:
        kumo_span_a = senkou_span_a
        kumo_span_b = senkou_span_b
    
    kumo_top = max(kumo_span_a, kumo_span_b)
    kumo_bottom = min(kumo_span_a, kumo_span_b)
    
    # Future Kumo (projected)
    kumo_future_top = max(senkou_span_a, senkou_span_b)
    kumo_future_bottom = min(senkou_span_a, senkou_span_b)
    
    return IchimokuComponents(
        tenkan_sen=round(tenkan_sen, 2),
        kijun_sen=round(kijun_sen, 2),
        senkou_span_a=round(senkou_span_a, 2),
        senkou_span_b=round(senkou_span_b, 2),
        chikou_span=round(chikou_span, 2),
        kumo_top=round(kumo_top, 2),
        kumo_bottom=round(kumo_bottom, 2),
        kumo_future_top=round(kumo_future_top, 2),
        kumo_future_bottom=round(kumo_future_bottom, 2)
    )


def detect_tk_cross(highs: np.ndarray, lows: np.ndarray,
                    tenkan_period: int = 9, kijun_period: int = 26,
                    lookback: int = 5) -> str:
    """
    Detect Tenkan/Kijun cross (TK Cross).
    
    Args:
        highs: Array of highs
        lows: Array of lows
        tenkan_period: Tenkan period
        kijun_period: Kijun period
        lookback: Candles to search for the cross
    
    Returns:
        "BULLISH", "BEARISH" or "NONE"
    """
    if len(highs) < kijun_period + lookback:
        return "NONE"
    
    # Calculate Tenkan and Kijun series
    tenkan_series = _calculate_donchian_middle_series(highs, lows, tenkan_period)
    kijun_series = _calculate_donchian_middle_series(highs, lows, kijun_period)
    
    # Check crosses in the most recent candles
    for i in range(-lookback, 0):
        if i == -lookback:
            continue
        
        prev_tenkan = tenkan_series[i - 1]
        prev_kijun = kijun_series[i - 1]
        curr_tenkan = tenkan_series[i]
        curr_kijun = kijun_series[i]
        
        # Golden Cross (Tenkan crosses above Kijun)
        if prev_tenkan <= prev_kijun and curr_tenkan > curr_kijun:
            return "BULLISH"
        
        # Death Cross (Tenkan crosses below Kijun)
        if prev_tenkan >= prev_kijun and curr_tenkan < curr_kijun:
            return "BEARISH"
    
    return "NONE"


def analyze_ichimoku_signals(ichimoku: IchimokuComponents,
                              current_price: float,
                              highs: np.ndarray, lows: np.ndarray,
                              closes: np.ndarray,
                              kijun_period: int = 26) -> IchimokuSignals:
    """
    Analyze all Ichimoku signals.
    
    Args:
        ichimoku: Calculated components
        current_price: Current price
        highs: Array of highs
        lows: Array of lows
        closes: Array of closes
        kijun_period: Kijun period (for Chikou)
    
    Returns:
        IchimokuSignals with all signals
    """
    # 1. TK Cross
    tk_cross = detect_tk_cross(highs, lows)
    
    # 2. Price position vs Kumo
    if current_price > ichimoku.kumo_top:
        price_vs_kumo = "ABOVE"
    elif current_price < ichimoku.kumo_bottom:
        price_vs_kumo = "BELOW"
    else:
        price_vs_kumo = "INSIDE"
    
    # 3. Chikou Span confirmation
    # Chikou (current close) must be above/below the price from 26 periods ago
    chikou_confirmation = False
    if len(closes) > kijun_period:
        price_26_ago = closes[-kijun_period - 1]
        if price_vs_kumo == "ABOVE" and ichimoku.chikou_span > price_26_ago:
            chikou_confirmation = True
        elif price_vs_kumo == "BELOW" and ichimoku.chikou_span < price_26_ago:
            chikou_confirmation = True
    
    # 4. Color of the future Kumo
    if ichimoku.senkou_span_a > ichimoku.senkou_span_b:
        kumo_future_color = "GREEN"
    else:
        kumo_future_color = "RED"
    
    # 5. Kumo Twist (color change)
    kumo_twist = False
    if ichimoku.kumo_top != ichimoku.kumo_future_top:
        # Check whether there is a change in dominance
        current_a_on_top = ichimoku.kumo_top == ichimoku.senkou_span_a
        future_a_on_top = ichimoku.kumo_future_top == ichimoku.senkou_span_a
        kumo_twist = current_a_on_top != future_a_on_top
    
    # 6. Overall signal
    bullish_count = 0
    bearish_count = 0
    
    if tk_cross == "BULLISH":
        bullish_count += 2
    elif tk_cross == "BEARISH":
        bearish_count += 2
    
    if price_vs_kumo == "ABOVE":
        bullish_count += 2
    elif price_vs_kumo == "BELOW":
        bearish_count += 2
    
    if chikou_confirmation:
        if price_vs_kumo == "ABOVE":
            bullish_count += 1
        elif price_vs_kumo == "BELOW":
            bearish_count += 1
    
    if kumo_future_color == "GREEN":
        bullish_count += 1
    else:
        bearish_count += 1
    
    if ichimoku.tenkan_sen > ichimoku.kijun_sen:
        bullish_count += 1
    else:
        bearish_count += 1
    
    # Determine overall signal
    diff = bullish_count - bearish_count
    if diff >= 5:
        overall_signal = "STRONG_BULLISH"
    elif diff >= 2:
        overall_signal = "BULLISH"
    elif diff <= -5:
        overall_signal = "STRONG_BEARISH"
    elif diff <= -2:
        overall_signal = "BEARISH"
    else:
        overall_signal = "NEUTRAL"
    
    return IchimokuSignals(
        tk_cross=tk_cross,
        price_vs_kumo=price_vs_kumo,
        chikou_confirmation=chikou_confirmation,
        kumo_future_color=kumo_future_color,
        kumo_twist=kumo_twist,
        overall_signal=overall_signal
    )


def calculate_ichimoku_score(signals: IchimokuSignals) -> int:
    """
    Calculate score modifier based on Ichimoku.
    
    Args:
        signals: Ichimoku signals
    
    Returns:
        Score modifier (-15 to +15)
    """
    score = 0
    
    # TK Cross
    if signals.tk_cross == "BULLISH":
        score += 4
    elif signals.tk_cross == "BEARISH":
        score -= 4
    
    # Position vs Kumo
    if signals.price_vs_kumo == "ABOVE":
        score += 4
    elif signals.price_vs_kumo == "BELOW":
        score -= 4
    elif signals.price_vs_kumo == "INSIDE":
        score -= 1  # Indecision
    
    # Chikou confirmation
    if signals.chikou_confirmation:
        if signals.price_vs_kumo == "ABOVE":
            score += 3
        elif signals.price_vs_kumo == "BELOW":
            score -= 3
    
    # Future Kumo
    if signals.kumo_future_color == "GREEN":
        score += 2
    else:
        score -= 2
    
    # Kumo Twist
    if signals.kumo_twist:
        score += 2 if signals.kumo_future_color == "GREEN" else -2
    
    return max(-15, min(15, score))


def analyze_ichimoku(highs: np.ndarray, lows: np.ndarray,
                      closes: np.ndarray) -> Dict:
    """
    Main Ichimoku analysis function.
    
    Args:
        highs: Array of highs
        lows: Array of lows
        closes: Array of closes
    
    Returns:
        Dict with complete Ichimoku analysis
    """
    current_price = float(closes[-1])
    
    # Calculate components
    ichimoku = calculate_ichimoku(highs, lows, closes)
    
    # Analyze signals
    signals = analyze_ichimoku_signals(ichimoku, current_price, highs, lows, closes)
    
    # Calculate score
    score_modifier = calculate_ichimoku_score(signals)
    
    # Generate summary
    user_summary = _generate_ichimoku_summary(ichimoku, signals, current_price)
    
    return {
        "tenkan_sen": ichimoku.tenkan_sen,
        "kijun_sen": ichimoku.kijun_sen,
        "senkou_span_a": ichimoku.senkou_span_a,
        "senkou_span_b": ichimoku.senkou_span_b,
        "chikou_span": ichimoku.chikou_span,
        "kumo": {
            "top": ichimoku.kumo_top,
            "bottom": ichimoku.kumo_bottom,
            "thickness": round(ichimoku.kumo_top - ichimoku.kumo_bottom, 2),
            "color": "GREEN" if ichimoku.senkou_span_a > ichimoku.senkou_span_b else "RED"
        },
        "kumo_future": {
            "top": ichimoku.kumo_future_top,
            "bottom": ichimoku.kumo_future_bottom,
            "color": signals.kumo_future_color
        },
        "signals": {
            "tk_cross": signals.tk_cross,
            "price_vs_kumo": signals.price_vs_kumo,
            "chikou_confirmation": signals.chikou_confirmation,
            "kumo_twist": signals.kumo_twist
        },
        "strength": signals.overall_signal,
        "score_modifier": score_modifier,
        "user_summary": user_summary
    }


def _generate_ichimoku_summary(ichimoku: IchimokuComponents,
                                signals: IchimokuSignals,
                                current_price: float) -> str:
    """
    Generate user-friendly summary in Portuguese.
    """
    parts = []
    
    # Main signal
    signal_map = {
        "STRONG_BULLISH": "🟢 ALTISTA FORTE",
        "BULLISH": "🟢 Altista",
        "NEUTRAL": "⚪ Neutro",
        "BEARISH": "🔴 Baixista",
        "STRONG_BEARISH": "🔴 BAIXISTA FORTE"
    }
    parts.append(f"Ichimoku: {signal_map.get(signals.overall_signal, 'Indefinido')}")
    
    # Position vs Kumo
    kumo_descriptions = {
        "ABOVE": f"Preço ACIMA da Kumo ({ichimoku.kumo_top:.2f})",
        "BELOW": f"Preço ABAIXO da Kumo ({ichimoku.kumo_bottom:.2f})",
        "INSIDE": f"Preço DENTRO da Kumo (zona de indecisão)"
    }
    parts.append(kumo_descriptions.get(signals.price_vs_kumo, ""))
    
    # TK Cross
    if signals.tk_cross != "NONE":
        cross_type = "altista" if signals.tk_cross == "BULLISH" else "baixista"
        parts.append(f"TK Cross {cross_type} recente")
    
    # Chikou
    if signals.chikou_confirmation:
        parts.append("✓ Chikou confirma tendência")
    
    # Future Kumo
    kumo_color = "verde (altista)" if signals.kumo_future_color == "GREEN" else "vermelha (baixista)"
    parts.append(f"Kumo futura: {kumo_color}")
    
    # Important levels
    parts.append(f"Tenkan: {ichimoku.tenkan_sen:.2f} | Kijun: {ichimoku.kijun_sen:.2f}")
    
    return " | ".join(parts)
