"""
Advanced Scoring - Confluence System with Modifiers and Vetoes

VERSION 3.0: Veto system rewritten to be less aggressive.
Vetoes now require a COMBINATION of multiple factors (never a single factor).
Modifiers with a symmetric range (-35 to +35).

Combines the existing base score with modifiers from the advanced analyses.
The base score (0-100) remains unchanged, and the advanced analyses
act as modifiers that adjust the final score.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field


@dataclass
class VetoResult:
    """Result of the veto check."""
    has_veto: bool
    has_critical_veto: bool
    vetos: List[str] = field(default_factory=list)
    critical_vetos: List[str] = field(default_factory=list)
    forced_recommendation: Optional[str] = None
    max_stars: int = 5


@dataclass
class AdvancedScoreResult:
    """Result of the advanced scoring."""
    base_score: int
    advanced_modifier: int
    final_score: int
    confidence_boost: int
    modifiers_breakdown: Dict[str, int]
    confluence_factors: List[str]
    risk_factors: List[str]
    recommendation_override: Optional[str]
    veto_result: Optional[VetoResult] = None


def calculate_structure_modifier(structure_analysis: Dict) -> Dict:
    """
    Calculates the modifier based on market structure.

    Args:
        structure_analysis: Result of the structure analysis

    Returns:
        Dict with modifier and reasons
    """
    modifier = structure_analysis.get("score_modifier", 0)
    reasons: List[str] = []

    structure_type = structure_analysis.get("structure_type", "RANGING")
    bos = structure_analysis.get("bos_detected", False)
    choch = structure_analysis.get("choch_detected", False)

    if structure_type == "BULLISH":
        reasons.append("✅ Estrutura de mercado ALTISTA (HH + HL)")
    elif structure_type == "BEARISH":
        reasons.append("⚠️ Estrutura de mercado BAIXISTA (LH + LL)")
    else:
        reasons.append("↔️ Mercado sem estrutura clara (lateral)")

    if bos:
        direction = structure_analysis.get("break_direction", "")
        if direction == "BULLISH":
            reasons.append("🚀 BOS de alta detectado - continuação de tendência")
        else:
            reasons.append("📉 BOS de baixa detectado")

    if choch:
        direction = structure_analysis.get("break_direction", "")
        if direction == "BULLISH":
            reasons.append("🔄 CHOCH bullish - possível reversão para ALTA")
        else:
            reasons.append("🔄 CHOCH bearish - possível reversão para BAIXA")

    return {
        "modifier": modifier,
        "reasons": reasons,
        "weight": 1.0  # Total weight
    }


def calculate_regime_modifier(regime_analysis: Dict) -> Dict:
    """
    Calculates the modifier based on market regime.

    Args:
        regime_analysis: Result of the regime analysis

    Returns:
        Dict with modifier and reasons
    """
    modifier = regime_analysis.get("score_modifier", 0)
    reasons: List[str] = []

    regime_type = regime_analysis.get("type", "RANGING")
    strength = regime_analysis.get("strength", "FRACO")
    alignment = regime_analysis.get("structure_alignment", False)

    regime_names = {
        "TRENDING_UP": "Tendência de Alta",
        "TRENDING_DOWN": "Tendência de Baixa",
        "RANGING": "Lateral",
        "VOLATILE": "Alta Volatilidade"
    }

    reasons.append(f"📊 Regime: {regime_names.get(regime_type, regime_type)} ({strength})")

    if alignment:
        reasons.append("✅ Estrutura alinhada com regime")
    else:
        reasons.append("⚠️ Estrutura e regime divergentes - cautela")
        modifier -= 2  # Additional penalty for divergence

    if regime_type == "VOLATILE":
        reasons.append("⚡ Volatilidade ALTA - considere reduzir posição")

    return {
        "modifier": modifier,
        "reasons": reasons,
        "weight": 1.0
    }


def calculate_volume_profile_modifier(volume_profile_analysis: Dict) -> Dict:
    """
    Calculates the modifier based on the volume profile.

    Args:
        volume_profile_analysis: Result of the volume profile analysis

    Returns:
        Dict with modifier and reasons
    """
    modifier = volume_profile_analysis.get("score_modifier", 0)
    reasons: List[str] = []

    poc = volume_profile_analysis.get("poc", 0)
    vah = volume_profile_analysis.get("vah", 0)
    val = volume_profile_analysis.get("val", 0)
    position = volume_profile_analysis.get("price_position", "")
    in_value_area = volume_profile_analysis.get("in_value_area", False)

    if poc > 0:
        reasons.append(f"📊 POC: {poc:.2f} | VAH: {vah:.2f} | VAL: {val:.2f}")

    if position == "LOWER_VALUE_AREA":
        reasons.append("🟢 Preço na parte inferior da área de valor - zona de interesse")
    elif position == "BELOW_VALUE_AREA":
        reasons.append("🟢 Preço abaixo da área de valor - potencial retorno")
    elif position == "ABOVE_VALUE_AREA":
        reasons.append("🔴 Preço acima da área de valor - risco de retorno")
    elif position == "UPPER_VALUE_AREA":
        reasons.append("⚠️ Preço na parte superior - espaço limitado para alta")

    return {
        "modifier": modifier,
        "reasons": reasons,
        "weight": 1.0
    }


def calculate_liquidity_modifier(liquidity_analysis: Dict) -> Dict:
    """
    Calculates the modifier based on liquidity zones.

    Args:
        liquidity_analysis: Result of the liquidity analysis

    Returns:
        Dict with modifier and reasons
    """
    modifier = liquidity_analysis.get("score_modifier", 0)
    reasons: List[str] = []

    stop_hunt = liquidity_analysis.get("stop_hunt_detected", False)
    stop_hunt_dir = liquidity_analysis.get("stop_hunt_direction", "")
    risk_level = liquidity_analysis.get("risk_level", "LOW")
    risk_factors = liquidity_analysis.get("risk_factors", [])

    if stop_hunt:
        if stop_hunt_dir == "BULLISH":
            reasons.append("🎯 STOP HUNT de ALTA detectado - oportunidade após varredura")
        else:
            reasons.append("⚠️ STOP HUNT de BAIXA detectado - sinal de fraqueza")

    if risk_level == "HIGH":
        reasons.append("🚫 RISCO ALTO: Preço próximo a zonas de liquidez")
        modifier -= 3  # Additional penalty
    elif risk_level == "MEDIUM":
        reasons.append("⚠️ Risco moderado de liquidez")

    for factor in risk_factors[:2]:  # Maximum 2 factors
        reasons.append(f"   └─ {factor}")

    return {
        "modifier": modifier,
        "reasons": reasons,
        "weight": 1.0
    }


def calculate_fvg_modifier(fvg_analysis: Dict) -> Dict:
    """
    Calculates the modifier based on Fair Value Gaps.

    Args:
        fvg_analysis: Result of the FVG analysis

    Returns:
        Dict with modifier and reasons
    """
    modifier = fvg_analysis.get("score_modifier", 0)
    reasons: List[str] = []

    nearest_bullish = fvg_analysis.get("nearest_bullish")
    nearest_bearish = fvg_analysis.get("nearest_bearish")
    unfilled_bullish = fvg_analysis.get("unfilled_bullish_count", 0)
    unfilled_bearish = fvg_analysis.get("unfilled_bearish_count", 0)

    if unfilled_bullish > 0 or unfilled_bearish > 0:
        reasons.append(f"📊 FVGs não preenchidos: {unfilled_bullish} alta | {unfilled_bearish} baixa")

    if nearest_bullish:
        dist = nearest_bullish.get("distance_pct", 0)
        if dist < 5:
            reasons.append(f"🟢 FVG de suporte em {nearest_bullish['bottom']:.2f}-{nearest_bullish['top']:.2f}")

    if nearest_bearish:
        dist = nearest_bearish.get("distance_pct", 0)
        if dist < 5:
            reasons.append(f"🔴 FVG de resistência em {nearest_bearish['bottom']:.2f}-{nearest_bearish['top']:.2f}")

    return {
        "modifier": modifier,
        "reasons": reasons,
        "weight": 1.0
    }


def check_vetos(structure_analysis: Dict, regime_analysis: Dict,
                liquidity_analysis: Dict, risk_factors: List[str],
                indicators: Optional[Dict] = None) -> VetoResult:
    """
    Veto system based on COMBINATIONS of factors.

    VERSION 3.0: No single factor blocks a buy. Only combinations
    of multiple aligned factors trigger vetoes, making the system
    much more permissive and realistic.

    Normal vetoes (3) force a maximum of WAIT (3 stars)
    Critical vetoes (2) force AVOID (1 star)

    Args:
        structure_analysis: Market structure analysis
        regime_analysis: Regime analysis
        liquidity_analysis: Liquidity analysis
        risk_factors: List of identified risk factors
        indicators: Basic indicators (optional, for RSI, distSma20, obv_trend)

    Returns:
        VetoResult with active vetoes and the forced recommendation
    """
    vetos: List[str] = []
    critical_vetos: List[str] = []

    structure_type = structure_analysis.get("structure_type", "RANGING")
    regime_type = regime_analysis.get("type", "RANGING")
    liq_high = liquidity_analysis.get("risk_level") == "HIGH"
    volatile = regime_type == "VOLATILE"

    # Extract indicators
    rsi = 50
    dist_sma20 = 0
    obv_trend = "NEUTRAL"
    if indicators:
        rsi = indicators.get("rsi", 50)
        dist_sma20 = indicators.get("distSma20", 0)
        obv_trend = indicators.get("obvTrend", "NEUTRAL")

    # ======================================
    # NORMAL VETOES (force a maximum of WAIT)
    # Require 2+ aligned factors
    # ======================================

    # 1. Structure BEARISH + Regime TRENDING_DOWN + bearish OBV (3 factors against)
    if (structure_type == "BEARISH" and regime_type == "TRENDING_DOWN"
            and obv_trend == "BEARISH"):
        vetos.append("📉 BEARISH_COMBO: Estrutura + Regime + OBV todos em baixa")

    # 2. Liquidity HIGH + Regime VOLATILE (institutional trap)
    if liq_high and volatile:
        vetos.append("⚡ LIQUIDITY_TRAP: Liquidez HIGH + Regime VOLATILE")

    # 3. RSI > 80 + distSma20 > 15% + structure != BULLISH (extreme overbought without support)
    if rsi > 80 and dist_sma20 > 15 and structure_type != "BULLISH":
        vetos.append(f"🔴 OVERBOUGHT_COMBO: RSI {rsi:.1f} + {dist_sma20:.1f}% acima SMA20 sem estrutura de alta")

    # ======================================
    # CRITICAL VETOES (force AVOID)
    # Require multiple serious factors
    # ======================================

    # 1. All aligned bearish: Structure BEARISH + TRENDING_DOWN + Liquidity HIGH + BEARISH Stop Hunt
    stop_hunt_bearish = (liquidity_analysis.get("stop_hunt_detected")
                         and liquidity_analysis.get("stop_hunt_direction") == "BEARISH")
    if (structure_type == "BEARISH" and regime_type == "TRENDING_DOWN"
            and liq_high and stop_hunt_bearish):
        critical_vetos.append("🛑 FULL_BEARISH: Estrutura + Regime + Liquidez + Stop Hunt todos em baixa")

    # 2. Many risk factors (>=5)
    if len(risk_factors) >= 5:
        critical_vetos.append(f"🛑 EXTREME_RISK: {len(risk_factors)} fatores de risco!")

    # Determine the result
    has_veto = len(vetos) > 0
    has_critical = len(critical_vetos) > 0

    forced_rec = None
    max_stars = 5

    if has_critical:
        forced_rec = "EVITAR"
        max_stars = 1
    elif has_veto:
        forced_rec = "AGUARDAR"
        max_stars = 3

    return VetoResult(
        has_veto=has_veto,
        has_critical_veto=has_critical,
        vetos=vetos,
        critical_vetos=critical_vetos,
        forced_recommendation=forced_rec,
        max_stars=max_stars
    )


def calculate_advanced_score(base_score: int,
                              structure_analysis: Dict,
                              regime_analysis: Dict,
                              volume_profile_analysis: Dict,
                              liquidity_analysis: Dict,
                              fvg_analysis: Dict,
                              indicators: Optional[Dict] = None) -> AdvancedScoreResult:
    """
    Calculates the final score combining base + advanced modifiers.

    VERSION 3.0:
    - Symmetric modifier range: -35 to +35
    - Veto system based on combinations (less aggressive)

    The base score (0-100) of the existing system remains unchanged.
    The advanced modifiers adjust the score by -35 to +35 points.

    Args:
        base_score: Base score from the existing system (0-100)
        structure_analysis: Market structure analysis
        regime_analysis: Regime analysis
        volume_profile_analysis: Volume profile analysis
        liquidity_analysis: Liquidity analysis
        fvg_analysis: FVG analysis
        indicators: Basic indicators (optional, for vetoes)

    Returns:
        AdvancedScoreResult with the final score, details and vetoes
    """
    # Calculate individual modifiers
    structure_mod = calculate_structure_modifier(structure_analysis)
    regime_mod = calculate_regime_modifier(regime_analysis)
    volume_mod = calculate_volume_profile_modifier(volume_profile_analysis)
    liquidity_mod = calculate_liquidity_modifier(liquidity_analysis)
    fvg_mod = calculate_fvg_modifier(fvg_analysis)

    # Sum the modifiers
    total_modifier = (
        structure_mod["modifier"] +
        regime_mod["modifier"] +
        volume_mod["modifier"] +
        liquidity_mod["modifier"] +
        fvg_mod["modifier"]
    )

    # Symmetric range: -35 to +35
    total_modifier = max(-35, min(35, total_modifier))

    # Calculate the final score
    final_score = max(0, min(100, base_score + total_modifier))

    # Collect confluence and risk factors
    confluence_factors: List[str] = []
    risk_factors: List[str] = []

    all_reasons = (
        structure_mod["reasons"] +
        regime_mod["reasons"] +
        volume_mod["reasons"] +
        liquidity_mod["reasons"] +
        fvg_mod["reasons"]
    )

    for reason in all_reasons:
        if "✅" in reason or "🟢" in reason or "🎯" in reason or "🚀" in reason:
            confluence_factors.append(reason)
        elif "⚠️" in reason or "🔴" in reason or "🚫" in reason or "📉" in reason:
            risk_factors.append(reason)

    # Check vetoes
    veto_result = check_vetos(
        structure_analysis=structure_analysis,
        regime_analysis=regime_analysis,
        liquidity_analysis=liquidity_analysis,
        risk_factors=risk_factors,
        indicators=indicators
    )

    # Calculate confidence boost based on consistency
    positive_count = len(confluence_factors)
    negative_count = len(risk_factors)

    if positive_count >= 3 and negative_count <= 1:
        confidence_boost = 15
    elif positive_count >= 2 and negative_count <= 1:
        confidence_boost = 10
    elif negative_count >= 3:
        confidence_boost = -10
    elif veto_result.has_veto:
        confidence_boost = -15  # Reduce confidence when there is a veto
    else:
        confidence_boost = 0

    # Recommendation override in extreme cases
    recommendation_override = None

    # Override for bullish stop hunt (only if there are no critical vetoes)
    if not veto_result.has_critical_veto:
        if liquidity_analysis.get("stop_hunt_detected") and liquidity_analysis.get("stop_hunt_direction") == "BULLISH":
            if structure_analysis.get("structure_type") in ["BULLISH", "RANGING"]:
                recommendation_override = "COMPRA_OPORTUNIDADE"

    # Override for high liquidity risk
    if liquidity_analysis.get("risk_level") == "HIGH":
        recommendation_override = "AGUARDAR_LIQUIDEZ"

    # Override for CHOCH
    if structure_analysis.get("choch_detected"):
        if structure_analysis.get("break_direction") == "BULLISH":
            recommendation_override = "POSSIVEL_REVERSAO_ALTA"
        else:
            recommendation_override = "POSSIVEL_REVERSAO_BAIXA"

    # Critical veto override has maximum priority
    if veto_result.has_critical_veto:
        recommendation_override = "VETO_CRITICO"
    elif veto_result.has_veto and recommendation_override not in ["AGUARDAR_LIQUIDEZ", "POSSIVEL_REVERSAO_BAIXA"]:
        recommendation_override = "VETO_ATIVO"

    return AdvancedScoreResult(
        base_score=base_score,
        advanced_modifier=total_modifier,
        final_score=final_score,
        confidence_boost=confidence_boost,
        modifiers_breakdown={
            "structure": structure_mod["modifier"],
            "regime": regime_mod["modifier"],
            "volume_profile": volume_mod["modifier"],
            "liquidity": liquidity_mod["modifier"],
            "fvg": fvg_mod["modifier"]
        },
        confluence_factors=confluence_factors[:5],  # Top 5
        risk_factors=risk_factors[:5],
        recommendation_override=recommendation_override,
        veto_result=veto_result
    )


def get_final_recommendation(advanced_result: AdvancedScoreResult,
                              base_recommendation: str) -> Dict:
    """
    Generates the final recommendation combining base + advanced analysis.

    VERSION 3.0: Thresholds updated to align with scoring.py.
    Combination-based vetoes trigger much less often.

    Args:
        advanced_result: Result of the advanced scoring
        base_recommendation: Recommendation from the base system

    Returns:
        Dict with the final recommendation, vetoes and details
    """
    final_score = advanced_result.final_score
    override = advanced_result.recommendation_override
    veto_result = advanced_result.veto_result

    # Determine the base recommendation from the score
    if final_score >= 65:
        recommendation = "COMPRA_FORTE"
        stars = 5
    elif final_score >= 55:
        recommendation = "COMPRA"
        stars = 4
    elif final_score >= 38:
        recommendation = "AGUARDAR"
        stars = 3 if final_score >= 45 else 2
    else:
        recommendation = "EVITAR"
        stars = 1

    # Apply override if there is one
    override_note = None
    veto_notes: List[str] = []

    if override:
        if override == "COMPRA_OPORTUNIDADE":
            # Only applies if there are no vetoes
            if not veto_result or not veto_result.has_veto:
                recommendation = "COMPRA"
                override_note = "Stop Hunt de alta detectado - oportunidade"
                stars = max(stars, 4)
        elif override == "AGUARDAR_LIQUIDEZ":
            if recommendation in ["COMPRA", "COMPRA_FORTE"]:
                recommendation = "AGUARDAR"
            override_note = "Risco de liquidez alto - aguardar"
            stars = min(stars, 3)
        elif override == "POSSIVEL_REVERSAO_ALTA":
            recommendation = "ATENÇÃO_COMPRA"
            override_note = "CHOCH bullish - possível reversão para alta"
        elif override == "POSSIVEL_REVERSAO_BAIXA":
            recommendation = "ATENÇÃO_VENDA"
            override_note = "CHOCH bearish - possível reversão para baixa"
            stars = min(stars, 2)
        # Vetoes have maximum priority
        elif override == "VETO_CRITICO":
            recommendation = "EVITAR"
            override_note = "⛔ VETO CRÍTICO: Múltiplos fatores de alto risco"
            stars = 1
            if veto_result:
                veto_notes = veto_result.critical_vetos + veto_result.vetos
        elif override == "VETO_ATIVO":
            # Prevents BUY, but allows keeping WAIT/AVOID
            if recommendation in ["COMPRA", "COMPRA_FORTE", "ATENÇÃO_COMPRA"]:
                recommendation = "AGUARDAR"
            override_note = "🚫 VETO: Condições de risco impedem compra"
            if veto_result:
                stars = min(stars, veto_result.max_stars)
                veto_notes = veto_result.vetos

    # Final check: if there is a critical veto, always force AVOID
    if veto_result and veto_result.has_critical_veto:
        if recommendation not in ["EVITAR"]:
            recommendation = "EVITAR"
            stars = 1
            if not override_note:
                override_note = "⛔ VETO CRÍTICO ATIVO"

    # If there is a normal veto and the recommendation is a buy, force WAIT
    elif veto_result and veto_result.has_veto:
        if recommendation in ["COMPRA", "COMPRA_FORTE", "ATENÇÃO_COMPRA"]:
            recommendation = "AGUARDAR"
            stars = min(stars, 3)
            if not override_note:
                override_note = "🚫 VETO ATIVO: Aguardar condições melhores"

    # Calculate confidence (reduced when there are vetoes)
    if veto_result and veto_result.has_critical_veto:
        confidence = "BAIXA"
    elif veto_result and veto_result.has_veto:
        confidence = "BAIXA"
    elif len(advanced_result.confluence_factors) >= 3:
        confidence = "ALTA"
    elif len(advanced_result.confluence_factors) >= 2:
        confidence = "MÉDIA"
    else:
        confidence = "BAIXA"

    return {
        "recommendation": recommendation,
        "stars": stars,
        "score": final_score,
        "confidence": confidence,
        "override_note": override_note,
        "confluence_count": len(advanced_result.confluence_factors),
        "risk_count": len(advanced_result.risk_factors),
        "veto_active": veto_result.has_veto if veto_result else False,
        "veto_critical": veto_result.has_critical_veto if veto_result else False,
        "veto_reasons": veto_notes[:5] if veto_notes else [],
        "veto_count": len(veto_result.vetos) + len(veto_result.critical_vetos) if veto_result else 0
    }
