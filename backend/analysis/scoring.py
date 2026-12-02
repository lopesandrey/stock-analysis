"""
Scoring System - Score calculation by category

Calculates the base score with 5 categories: momentum, trend, volume, volatility, patterns.
Advanced analyses (structure, regime, liquidity) are handled in advanced_scoring.py.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class ScoreResult:
    """Result of the score calculation."""
    final_score: int
    category_scores: Dict[str, int]
    confidence: int
    risk_level: str
    recommendation: str
    stars: int
    risk_factors: List[str] = field(default_factory=list)


def _linear_interp(value: float, low: float, high: float,
                   score_low: float, score_high: float) -> float:
    """Linear interpolation between two score points."""
    if high == low:
        return score_low
    t = (value - low) / (high - low)
    return score_low + t * (score_high - score_low)


def calculate_momentum_score(rsi: float, stoch_k: float, stoch_d: float,
                             mfi: float) -> Dict:
    """
    Calculates the momentum score.

    Args:
        rsi: RSI (0-100)
        stoch_k, stoch_d: Stochastic
        mfi: Money Flow Index (0-100)

    Returns:
        Dict with score and signals
    """
    score = 0
    signals: List[str] = []

    # RSI - gradient-based scoring
    if rsi > 80:
        score -= 25
        signals.append(f"⚠️ RSI EXTREMO: {rsi:.1f} - ALTO risco de correção")
    elif rsi > 70:
        # RSI 70-80: gradient from -5 to -15
        rsi_penalty = int(_linear_interp(rsi, 70, 80, -5, -15))
        score += rsi_penalty
        signals.append(f"🔴 RSI Sobrecomprado: {rsi:.1f}")
    elif rsi > 60:
        # RSI 60-70: gradient from -2 to -5
        rsi_penalty = int(_linear_interp(rsi, 60, 70, -2, -5))
        score += rsi_penalty
        signals.append(f"🔴 RSI elevado: {rsi:.1f}")
    elif rsi < 20:
        score += 15
        signals.append(f"🟢 RSI Muito Sobrevendido: {rsi:.1f}")
    elif rsi < 30:
        # RSI 20-30: gradient from +15 to +5
        rsi_bonus = int(_linear_interp(rsi, 20, 30, 15, 5))
        score += rsi_bonus
        signals.append(f"🟢 RSI Sobrevendido: {rsi:.1f}")
    elif rsi < 40:
        # RSI 30-40: gradient from +5 to +2
        rsi_bonus = int(_linear_interp(rsi, 30, 40, 5, 2))
        score += rsi_bonus
        signals.append(f"🟢 RSI moderadamente baixo: {rsi:.1f}")

    # Stochastic (symmetric)
    if stoch_k > 80 and stoch_d > 80:
        score -= 10
        signals.append(f"🔴 Estocástico sobrecomprado: %K={stoch_k:.1f}")
    elif stoch_k < 20 and stoch_d < 20:
        score += 10
        signals.append(f"🟢 Estocástico sobrevendido: %K={stoch_k:.1f}")

    # MFI (symmetric)
    if mfi > 80:
        score -= 10
        signals.append(f"🔴 MFI Sobrecomprado: {mfi:.1f}")
    elif mfi < 20:
        score += 10
        signals.append(f"🟢 MFI Sobrevendido: {mfi:.1f}")

    return {
        "score": max(-40, min(40, score)),
        "signals": signals,
    }


def calculate_trend_score(adx: float, plus_di: float, minus_di: float,
                          macd: float, macd_signal: float, macd_histogram: float,
                          sma20: float, sma50: float, sma200: float,
                          current_price: float, dist_sma20: float) -> Dict:
    """
    Calculates the trend score.

    Args:
        adx, plus_di, minus_di: ADX and directional indicators
        macd, macd_signal, macd_histogram: MACD
        sma20, sma50, sma200: Moving averages
        current_price: Current price
        dist_sma20: Percentage distance from SMA20

    Returns:
        Dict with score and signals
    """
    score = 0
    signals: List[str] = []

    # ADX - Trend strength (symmetric: +15/-15)
    if adx >= 25:
        if plus_di > minus_di:
            score += 15
            signals.append(f"🟢 Tendência de ALTA forte (ADX: {adx:.1f})")
        else:
            score -= 15
            signals.append(f"🔴 Tendência de BAIXA forte (ADX: {adx:.1f})")
    elif adx < 20:
        signals.append(f"⚪ Mercado lateral (ADX: {adx:.1f})")

    # MACD (symmetric: +10/-10)
    if macd > macd_signal:
        score += 10
        signals.append("🟢 MACD positivo (acima do sinal)")
    elif macd < macd_signal:
        score -= 10
        signals.append("🔴 MACD negativo (abaixo do sinal)")

    # Golden Cross / Death Cross (symmetric: +10/-10)
    if sma20 > sma50:
        score += 10
        signals.append("🟢 Golden Cross: SMA20 > SMA50")
    elif sma20 < sma50:
        score -= 10
        signals.append("🔴 Death Cross: SMA20 < SMA50")

    # Position vs SMA200 (symmetric: +10/-10)
    if current_price > sma200:
        score += 10
        signals.append("🟢 Acima da SMA200 - Tendência longo prazo positiva")
    else:
        score -= 10
        signals.append("🔴 Abaixo da SMA200 - Tendência longo prazo negativa")

    # Overextension (intentionally asymmetric - measures reversal risk)
    if dist_sma20 > 15:
        score -= 20
        signals.append(f"⚠️ Preço {dist_sma20:.1f}% ACIMA da SMA20 - Muito esticado")
    elif dist_sma20 > 10:
        score -= 10
        signals.append(f"🔴 Preço {dist_sma20:.1f}% acima da SMA20")
    elif dist_sma20 < -10:
        score += 10
        signals.append(f"🟢 Preço {abs(dist_sma20):.1f}% abaixo da SMA20 - Desconto")

    return {
        "score": max(-45, min(45, score)),
        "signals": signals,
    }


def calculate_volume_score(obv_trend: str, obv_divergence: bool,
                           volume_ratio: float, accumulation: bool,
                           distribution: bool, rsi: float) -> Dict:
    """
    Calculates the volume score.

    Args:
        obv_trend: OBV trend
        obv_divergence: Whether there is an OBV divergence
        volume_ratio: Volume ratio (5d/20d)
        accumulation: Whether there is an accumulation signal
        distribution: Whether there is a distribution signal
        rsi: RSI (for context)

    Returns:
        Dict with score and signals
    """
    score = 0
    signals: List[str] = []

    # OBV (symmetric: +10/-10)
    if obv_trend == "BULLISH":
        score += 10
        signals.append("🟢 OBV em tendência de alta")
    elif obv_trend == "BEARISH":
        score -= 10
        signals.append("🔴 OBV em tendência de baixa - Grandes players vendendo")

    # OBV divergence
    if obv_divergence:
        score -= 10
        signals.append("⚠️ Divergência no OBV - Possível reversão")

    # High volume in overbought = distribution
    if volume_ratio > 1.5 and rsi > 70:
        score -= 15
        signals.append("⚠️ Volume alto em sobrecompra - DISTRIBUIÇÃO em andamento")
    elif volume_ratio > 1.3 and rsi < 30:
        score += 15
        signals.append("🟢 Volume alto em sobrevenda - Possível ACUMULAÇÃO")

    # High volume with falling price = strong sell signal
    if volume_ratio > 1.5 and obv_trend == "BEARISH":
        score -= 10
        signals.append("⚠️ Volume alto + OBV bearish - Pressão vendedora forte")

    # Accumulation/Distribution
    if accumulation:
        score += 10
        signals.append("🟢 Padrão de acumulação identificado")
    if distribution:
        score -= 10
        signals.append("🔴 Padrão de distribuição identificado - Vendas institucionais")

    return {
        "score": max(-45, min(45, score)),
        "signals": signals,
    }


def calculate_volatility_score(volatility: float, bb_position: float,
                               atr_pct: float) -> Dict:
    """
    Calculates the volatility score.

    Args:
        volatility: Percentage volatility
        bb_position: Position within the Bollinger Bands (0-100)
        atr_pct: ATR as a percentage of the price

    Returns:
        Dict with score and signals
    """
    score = 0
    signals: List[str] = []

    # Volatility
    if volatility < 1.5:
        score += 5
        signals.append(f"Volatilidade baixa: {volatility:.2f}%")
    elif volatility > 4:
        score -= 10
        signals.append(f"⚠️ Volatilidade ALTA: {volatility:.2f}%")

    # Bollinger Bands position
    if bb_position > 95:
        score -= 15
        signals.append("⚠️ Preço ACIMA da Banda Superior de Bollinger")
    elif bb_position > 90:
        score -= 10
        signals.append("🔴 Preço próximo ao topo das Bandas")
    elif bb_position < 5:
        score += 10
        signals.append("🟢 Preço ABAIXO da Banda Inferior de Bollinger")
    elif bb_position < 10:
        score += 5
        signals.append("🟢 Preço próximo ao fundo das Bandas")

    return {
        "score": max(-30, min(30, score)),
        "signals": signals,
    }


def calculate_patterns_score(patterns: List[Dict]) -> Dict:
    """
    Calculates the score based on candlestick patterns.

    Args:
        patterns: List of detected patterns

    Returns:
        Dict with score and signals
    """
    score = 0
    signals: List[str] = []

    for pattern in patterns:
        name = pattern.get("name", "")
        pattern_type = pattern.get("type", "NEUTRAL")
        strength = pattern.get("strength", "WEAK")

        strength_mult = {"STRONG": 2, "MEDIUM": 1, "WEAK": 0.5}.get(strength, 1)

        if pattern_type == "BULLISH":
            score += int(5 * strength_mult)
            signals.append(f"🟢 Padrão {name} - {pattern.get('description', '')}")
        elif pattern_type == "BEARISH":
            score -= int(5 * strength_mult)
            signals.append(f"🔴 Padrão {name} - {pattern.get('description', '')}")

    return {
        "score": max(-20, min(20, score)),
        "signals": signals,
    }


def calculate_score(
    indicators: Dict,
    patterns: List[Dict] = None,
    regime_type: Optional[str] = None,
) -> ScoreResult:
    """
    Calculates the final score by combining the 5 base categories.

    VERSION 3.0: Adaptive weights by market regime.
    In a strong trend, trend/momentum weighs more.
    In a sideways market, momentum/volatility weighs more (mean-reversion).

    Args:
        indicators: Dict with all calculated indicators
        patterns: List of candlestick patterns (optional)
        regime_type: Regime type (TRENDING_UP, TRENDING_DOWN, RANGING, VOLATILE)

    Returns:
        ScoreResult with final score and details
    """
    if patterns is None:
        patterns = []

    # Adaptive weights by regime
    REGIME_WEIGHTS = {
        "TRENDING_UP": {
            "momentum": 0.20,
            "trend": 0.40,    # More weight on trend-following
            "volume": 0.20,
            "volatility": 0.05,
            "patterns": 0.15,
        },
        "TRENDING_DOWN": {
            "momentum": 0.20,
            "trend": 0.40,    # A strong downtrend is also informative
            "volume": 0.20,
            "volatility": 0.05,
            "patterns": 0.15,
        },
        "RANGING": {
            "momentum": 0.35,  # More weight on mean-reversion (RSI, Stoch)
            "trend": 0.15,
            "volume": 0.20,
            "volatility": 0.15, # Bollinger more useful in a range
            "patterns": 0.15,
        },
        "VOLATILE": {
            "momentum": 0.25,
            "trend": 0.20,
            "volume": 0.25,   # Volume confirms moves in high volatility
            "volatility": 0.15, # More weight on risk management
            "patterns": 0.15,
        },
    }

    # Default weights (if regime is not available)
    default_weights = {
        "momentum": 0.25,
        "trend": 0.30,
        "volume": 0.20,
        "volatility": 0.10,
        "patterns": 0.15,
    }

    weights = REGIME_WEIGHTS.get(regime_type, default_weights) if regime_type else default_weights

    # Calculate scores by category
    momentum = calculate_momentum_score(
        indicators.get("rsi", 50),
        indicators.get("stochK", 50),
        indicators.get("stochD", 50),
        indicators.get("mfi", 50),
    )

    trend = calculate_trend_score(
        indicators.get("adx", 20),
        indicators.get("plusDI", 25),
        indicators.get("minusDI", 25),
        indicators.get("macd", 0),
        indicators.get("macdSignal", 0),
        indicators.get("macdHistogram", 0),
        indicators.get("sma20", 0),
        indicators.get("sma50", 0),
        indicators.get("sma200", 0),
        indicators.get("currentPrice", 0),
        indicators.get("distSma20", 0),
    )

    volume = calculate_volume_score(
        indicators.get("obvTrend", "NEUTRAL"),
        indicators.get("obvDivergence", False),
        indicators.get("volumeRatio", 1.0),
        indicators.get("accumulation", False),
        indicators.get("distribution", False),
        indicators.get("rsi", 50),
    )

    volatility = calculate_volatility_score(
        indicators.get("volatility", 2.0),
        indicators.get("bbPosition", 50),
        indicators.get("atrPct", 2.0),
    )

    patterns_result = calculate_patterns_score(patterns)

    # Weighted score (base 50)
    base_score = 50
    weighted_adjustment = (
        momentum["score"] * weights["momentum"] +
        trend["score"] * weights["trend"] +
        volume["score"] * weights["volume"] +
        volatility["score"] * weights["volatility"] +
        patterns_result["score"] * weights["patterns"]
    )

    final_score = int(max(0, min(100, base_score + weighted_adjustment)))

    # Collect all signals
    all_signals: List[str] = []
    all_signals.extend(momentum["signals"])
    all_signals.extend(trend["signals"])
    all_signals.extend(volume["signals"])
    all_signals.extend(volatility["signals"])
    all_signals.extend(patterns_result["signals"])

    # Identify risk factors
    risk_factors = [s for s in all_signals if "⚠️" in s]

    # Determine risk level
    if len(risk_factors) >= 4:
        risk_level = "CRÍTICO"
    elif len(risk_factors) >= 3:
        risk_level = "ALTO"
    elif len(risk_factors) >= 1:
        risk_level = "MÉDIO"
    else:
        risk_level = "BAIXO"

    # Calibrated thresholds (with fallback to defaults)
    try:
        from analysis.calibration import get_calibrated_thresholds
        _thresholds = get_calibrated_thresholds()
    except Exception:
        _thresholds = {}
    _buy_th = _thresholds.get("buy_threshold", 55)
    _hold_th = _thresholds.get("hold_threshold", 38)
    _s5 = _thresholds.get("stars_5_threshold", 65)
    _s4 = _thresholds.get("stars_4_threshold", 55)
    _s3 = _thresholds.get("stars_3_threshold", 45)
    _s2 = _thresholds.get("stars_2_threshold", 38)

    # Determine recommendation
    if final_score >= _buy_th:
        recommendation = "COMPRA"
    elif final_score >= _hold_th:
        recommendation = "AGUARDAR"
    else:
        recommendation = "EVITAR"

    # Stars derived from the score
    if final_score >= _s5:
        stars = 5
    elif final_score >= _s4:
        stars = 4
    elif final_score >= _s3:
        stars = 3
    elif final_score >= _s2:
        stars = 2
    else:
        stars = 1

    # Override for extreme overbought conditions
    rsi = indicators.get("rsi", 50)
    dist_sma20 = indicators.get("distSma20", 0)

    if rsi > 80 or dist_sma20 > 15:
        if recommendation == "COMPRA":
            recommendation = "AGUARDAR"
            stars = min(stars, 3)

    # Confidence based on signal consistency
    bullish_count = sum(1 for s in all_signals if "🟢" in s)
    bearish_count = sum(1 for s in all_signals if "🔴" in s)
    total_signals = bullish_count + bearish_count

    if total_signals > 0:
        consistency = abs(bullish_count - bearish_count) / total_signals
        confidence = int(50 + consistency * 40)
    else:
        confidence = 50

    category_scores = {
        "momentum": momentum["score"],
        "trend": trend["score"],
        "volume": volume["score"],
        "volatility": volatility["score"],
        "patterns": patterns_result["score"],
    }

    return ScoreResult(
        final_score=final_score,
        category_scores=category_scores,
        confidence=confidence,
        risk_level=risk_level,
        recommendation=recommendation,
        stars=stars,
        risk_factors=risk_factors,
    )
