"""
Institutional Flow - Detection of accumulation and distribution

Identifies "smart money" movements through:
- Abnormal volume (spikes) with direction analysis
- Advanced Accumulation/Distribution (A/D) line
- Money Flow Index (MFI) divergences
- Detection of institutional blocks (large orders)
- Volume at support/resistance zones
"""

from typing import Dict, List, Optional
import numpy as np


def analyze_institutional_flow(
    closes: List[float],
    highs: List[float],
    lows: List[float],
    volumes: List[float],
) -> Dict:
    """
    Analyzes institutional flow based on volume patterns.

    Args:
        closes: List of closing prices
        highs: List of highs
        lows: List of lows
        volumes: List of volumes

    Returns:
        Dict with institutional flow analysis
    """
    if len(closes) < 20:
        return _empty_result()

    closes_arr = np.array(closes, dtype=float)
    highs_arr = np.array(highs, dtype=float)
    lows_arr = np.array(lows, dtype=float)
    volumes_arr = np.array(volumes, dtype=float)

    # --- 1. Volume spikes (abnormal) ---
    volume_spikes = _detect_volume_spikes(closes_arr, volumes_arr)

    # --- 2. Advanced Accumulation/Distribution ---
    ad_analysis = _analyze_ad_line(closes_arr, highs_arr, lows_arr, volumes_arr)

    # --- 3. Smart Money Score ---
    smart_money = _calculate_smart_money_score(
        closes_arr, highs_arr, lows_arr, volumes_arr
    )

    # --- 4. Institutional block (large candles with volume) ---
    institutional_blocks = _detect_institutional_blocks(
        closes_arr, highs_arr, lows_arr, volumes_arr
    )

    # Consolidated score
    flow_score = _consolidate_flow_score(
        volume_spikes, ad_analysis, smart_money, institutional_blocks
    )

    return {
        "flow_score": flow_score["score"],
        "flow_direction": flow_score["direction"],
        "flow_strength": flow_score["strength"],
        "volume_spikes": volume_spikes,
        "ad_analysis": ad_analysis,
        "smart_money_score": smart_money,
        "institutional_blocks": institutional_blocks,
        "summary": flow_score["summary"],
    }


def _detect_volume_spikes(
    closes: np.ndarray, volumes: np.ndarray
) -> Dict:
    """Detects abnormal volume spikes."""
    if len(volumes) < 20:
        return {"detected": False, "spikes": []}

    avg_vol_20 = np.mean(volumes[-20:])
    std_vol = np.std(volumes[-20:])

    spikes = []
    for i in range(-5, 0):
        if len(volumes) + i < 0:
            continue
        vol = volumes[i]
        ratio = vol / avg_vol_20 if avg_vol_20 > 0 else 0

        if ratio > 2.0:  # Volume 2x above the average
            price_change = (
                (closes[i] - closes[i - 1]) / closes[i - 1] * 100
                if i - 1 >= -len(closes)
                else 0
            )
            spikes.append({
                "days_ago": abs(i),
                "volume_ratio": round(ratio, 1),
                "price_change": round(price_change, 2),
                "direction": "BULLISH" if price_change > 0 else "BEARISH",
            })

    return {
        "detected": len(spikes) > 0,
        "count": len(spikes),
        "spikes": spikes,
        "avg_volume_20d": round(float(avg_vol_20)),
        "latest_ratio": round(float(volumes[-1] / avg_vol_20), 2) if avg_vol_20 > 0 else 0,
    }


def _analyze_ad_line(
    closes: np.ndarray,
    highs: np.ndarray,
    lows: np.ndarray,
    volumes: np.ndarray,
) -> Dict:
    """Advanced Accumulation/Distribution Line."""
    hl_range = highs - lows
    # Avoid division by zero
    hl_range = np.where(hl_range == 0, 1, hl_range)

    # Money Flow Multiplier
    mfm = ((closes - lows) - (highs - closes)) / hl_range
    # Money Flow Volume
    mfv = mfm * volumes

    # Cumulative A/D Line
    ad_line = np.cumsum(mfv)

    # A/D line trend (last 10 vs last 20)
    if len(ad_line) >= 20:
        ad_recent = np.mean(ad_line[-5:])
        ad_older = np.mean(ad_line[-20:-10])
        ad_trend = "ACUMULACAO" if ad_recent > ad_older else "DISTRIBUICAO"

        # Divergence with price
        price_trend_up = closes[-1] > closes[-10] if len(closes) >= 10 else False
        ad_trend_up = ad_recent > ad_older

        has_divergence = price_trend_up != ad_trend_up
        divergence_type = None
        if has_divergence:
            if price_trend_up and not ad_trend_up:
                divergence_type = "BEARISH"  # Price rises but AD falls
            else:
                divergence_type = "BULLISH"  # Price falls but AD rises
    else:
        ad_trend = "INDEFINIDO"
        has_divergence = False
        divergence_type = None

    return {
        "trend": ad_trend,
        "has_divergence": has_divergence,
        "divergence_type": divergence_type,
    }


def _calculate_smart_money_score(
    closes: np.ndarray,
    highs: np.ndarray,
    lows: np.ndarray,
    volumes: np.ndarray,
) -> Dict:
    """
    Smart Money Score - measures whether institutional money is entering or leaving.

    Based on: candles with a large body + high volume + close
    in the upper half = institutional buying.
    """
    if len(closes) < 10:
        return {"score": 0, "interpretation": "NEUTRO"}

    # Analyze the last 10 candles
    bullish_pressure = 0
    bearish_pressure = 0

    opens = np.roll(closes, 1)  # Approximation: open ≈ previous close
    opens[0] = closes[0]

    avg_vol = np.mean(volumes[-20:]) if len(volumes) >= 20 else np.mean(volumes)

    for i in range(-10, 0):
        if abs(i) > len(closes):
            continue

        body = abs(closes[i] - opens[i])
        hl = highs[i] - lows[i]
        vol_ratio = volumes[i] / avg_vol if avg_vol > 0 else 1

        if hl == 0:
            continue

        body_ratio = body / hl  # Body vs wick

        # Significant candle: large body + volume above the average
        if body_ratio > 0.6 and vol_ratio > 1.2:
            if closes[i] > opens[i]:
                bullish_pressure += vol_ratio
            else:
                bearish_pressure += vol_ratio

    total = bullish_pressure + bearish_pressure
    if total == 0:
        return {"score": 0, "interpretation": "NEUTRO"}

    # Score from -100 to +100
    score = int(((bullish_pressure - bearish_pressure) / total) * 100)

    if score > 30:
        interpretation = "ACUMULACAO_INSTITUCIONAL"
    elif score < -30:
        interpretation = "DISTRIBUICAO_INSTITUCIONAL"
    else:
        interpretation = "NEUTRO"

    return {
        "score": score,
        "bullish_pressure": round(float(bullish_pressure), 1),
        "bearish_pressure": round(float(bearish_pressure), 1),
        "interpretation": interpretation,
    }


def _detect_institutional_blocks(
    closes: np.ndarray,
    highs: np.ndarray,
    lows: np.ndarray,
    volumes: np.ndarray,
) -> Dict:
    """Detects institutional blocks (candles with extreme volume)."""
    if len(closes) < 20:
        return {"detected": False, "blocks": []}

    avg_vol = np.mean(volumes[-20:])
    avg_body = np.mean(np.abs(np.diff(closes[-20:])))

    blocks = []
    for i in range(-10, 0):
        if abs(i) > len(closes):
            continue

        body = abs(closes[i] - closes[i - 1]) if i - 1 >= -len(closes) else 0
        vol_ratio = volumes[i] / avg_vol if avg_vol > 0 else 0
        body_ratio = body / avg_body if avg_body > 0 else 0

        # Institutional block: volume 3x + body 2x above the average
        if vol_ratio > 3.0 and body_ratio > 2.0:
            blocks.append({
                "days_ago": abs(i),
                "volume_ratio": round(float(vol_ratio), 1),
                "body_ratio": round(float(body_ratio), 1),
                "direction": "BULLISH" if closes[i] > closes[i - 1] else "BEARISH",
                "price_level": round(float(closes[i]), 2),
            })

    return {
        "detected": len(blocks) > 0,
        "count": len(blocks),
        "blocks": blocks,
    }


def _consolidate_flow_score(
    volume_spikes: Dict,
    ad_analysis: Dict,
    smart_money: Dict,
    institutional_blocks: Dict,
) -> Dict:
    """Consolidates all flow indicators into a score."""
    score = 0
    reasons = []

    # Smart money
    sm_score = smart_money.get("score", 0)
    if sm_score > 30:
        score += 3
        reasons.append("Pressao de compra institucional")
    elif sm_score < -30:
        score -= 3
        reasons.append("Pressao de venda institucional")

    # A/D Line
    ad_trend = ad_analysis.get("trend", "INDEFINIDO")
    if ad_trend == "ACUMULACAO":
        score += 2
        reasons.append("A/D line em acumulacao")
    elif ad_trend == "DISTRIBUICAO":
        score -= 2
        reasons.append("A/D line em distribuicao")

    # A/D divergence
    if ad_analysis.get("has_divergence"):
        div = ad_analysis.get("divergence_type")
        if div == "BULLISH":
            score += 2
            reasons.append("Divergencia bullish na A/D line")
        elif div == "BEARISH":
            score -= 2
            reasons.append("Divergencia bearish na A/D line")

    # Volume spikes
    for spike in volume_spikes.get("spikes", []):
        if spike["direction"] == "BULLISH":
            score += 1
        else:
            score -= 1

    # Institutional blocks
    for block in institutional_blocks.get("blocks", []):
        if block["direction"] == "BULLISH":
            score += 2
            reasons.append(f"Bloco institucional de compra ({block['days_ago']}d atras)")
        else:
            score -= 2
            reasons.append(f"Bloco institucional de venda ({block['days_ago']}d atras)")

    # Limit range
    score = max(-10, min(10, score))

    if score >= 5:
        direction = "BULLISH"
        strength = "FORTE"
    elif score >= 2:
        direction = "BULLISH"
        strength = "MODERADO"
    elif score <= -5:
        direction = "BEARISH"
        strength = "FORTE"
    elif score <= -2:
        direction = "BEARISH"
        strength = "MODERADO"
    else:
        direction = "NEUTRO"
        strength = "FRACO"

    summary = "; ".join(reasons) if reasons else "Fluxo institucional neutro"

    return {
        "score": score,
        "direction": direction,
        "strength": strength,
        "summary": summary,
    }


def _empty_result() -> Dict:
    return {
        "flow_score": 0,
        "flow_direction": "NEUTRO",
        "flow_strength": "INDEFINIDO",
        "volume_spikes": {"detected": False, "spikes": []},
        "ad_analysis": {"trend": "INDEFINIDO", "has_divergence": False},
        "smart_money_score": {"score": 0, "interpretation": "NEUTRO"},
        "institutional_blocks": {"detected": False, "blocks": []},
        "summary": "Dados insuficientes",
    }
