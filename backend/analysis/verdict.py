"""
Verdict System — Assertive and descriptive conclusions.

Generates a structured verdict from all the analysis data,
producing a contextual title, causal description, conviction and alignment.
"""

from __future__ import annotations

from typing import Dict, Optional

ALIGNMENT_LABELS = {
    "ALIGNED": "Sinais alinhados",
    "MOSTLY_ALIGNED": "Maioria alinhada",
    "DIVERGENT": "Sinais divergentes",
    "CONFLICTING": "Sinais conflitantes",
}

CATEGORY_LABELS = {
    "momentum": "momentum",
    "trend": "tendência",
    "volume": "volume",
    "volatility": "volatilidade",
    "patterns": "padrões",
}


def generate_verdict(
    score: int,
    recommendation: str,
    stars: int,
    trend: str,
    adx: float,
    signals_bullish: list[str],
    signals_bearish: list[str],
    risk_factors: list[str],
    category_scores: dict,
    confluence_data: Optional[dict],
    regime_analysis: Optional[dict],
    veto_active: bool = False,
    veto_critical: bool = False,
    veto_reasons: Optional[list[str]] = None,
    historical_context: Optional[Dict] = None,
) -> dict:
    """Generates a structured verdict from the complete analysis data."""

    # 1. Semantic trendStrength
    if adx >= 40:
        trend_strength = "FORTE"
    elif adx >= 25:
        trend_strength = "MODERADO"
    else:
        trend_strength = "FRACO"

    # 2. Conviction
    if recommendation == "COMPRA":
        if score >= 75:
            conviction = "FORTE"
        elif score >= 65:
            conviction = "MODERADO"
        else:
            conviction = "FRACO"
    elif recommendation == "EVITAR":
        conviction = "FORTE" if score < 25 else "MODERADO"
    else:
        conviction = "MODERADO"

    # 3. Conservative downgrade
    downgraded = False
    final_rec = recommendation
    final_stars = stars

    if recommendation == "COMPRA" and score < 60:
        bearish_count = len(signals_bearish)
        bullish_count = len(signals_bullish)
        confluence_dir = (confluence_data or {}).get("direction", "")
        if bearish_count >= bullish_count or confluence_dir in ("BEARISH", "MIXED"):
            final_rec = "AGUARDAR"
            final_stars = min(stars, 3)
            downgraded = True
            conviction = "FRACO"

    # 3b. Conviction adjustment via history
    historical_accuracy = None
    if historical_context:
        try:
            hist_win_rate = historical_context.get("win_rate")
            hist_sample = historical_context.get("sample_size", 0)
            hist_avg_return = historical_context.get("avg_return")
            if hist_win_rate is not None and hist_sample >= 10:
                if hist_win_rate < 40:
                    if conviction == "FORTE":
                        conviction = "MODERADO"
                    elif conviction == "MODERADO":
                        conviction = "FRACO"
                historical_accuracy = {
                    "win_rate": hist_win_rate,
                    "sample_size": hist_sample,
                    "avg_return": hist_avg_return,
                }
        except Exception:
            pass

    # 4. Contextual title
    if veto_critical:
        title = "Risco elevado — evitar operação"
    elif veto_active:
        title = "Veto ativo — operação não recomendada"
    elif downgraded:
        title = "Sinais divididos — aguardar confirmação"
    elif final_rec == "COMPRA":
        if conviction == "FORTE":
            title = "Forte oportunidade de compra"
        elif conviction == "MODERADO":
            title = "Oportunidade de compra com ressalvas"
        else:
            title = "Bom momento para analisar compra"
    elif final_rec == "AGUARDAR":
        title = "Momento de cautela — aguardar"
    elif final_rec == "EVITAR":
        title = "Condições desfavoráveis — evitar"
    else:
        title = "Momento de cautela — aguardar"

    # 5. Causal description
    # Main driver = category with the highest score
    driver = _get_main_driver(score, category_scores)
    trend_pt = {"ALTA": "alta", "BAIXA": "baixa", "LATERAL": "lateral"}.get(trend, trend.lower())
    strength_pt = {"FORTE": "forte", "MODERADO": "moderada", "FRACO": "fraca"}[trend_strength]

    if score >= 50:
        desc_score = f"Score {score} — impulsionado por {driver}"
    else:
        desc_score = f"Score {score} — pressionado por {driver}"

    desc_trend = f"Tendência de {trend_pt} {strength_pt}"

    # Confluence
    confluence_desc = ""
    if confluence_data:
        conf_dir = confluence_data.get("direction", "")
        if conf_dir == "BULLISH":
            confluence_desc = " com confluência alinhada"
        elif conf_dir == "BEARISH":
            confluence_desc = " com confluência bearish"
        elif conf_dir == "MIXED":
            confluence_desc = ", confluência diverge"

    # Risk
    risk_desc = ""
    if risk_factors:
        if len(risk_factors) >= 3:
            risk_desc = "Múltiplos fatores de risco"
        else:
            risk_desc = f"Monitorar: {risk_factors[0]}"

    description = f"{desc_score}. {desc_trend}{confluence_desc}. {risk_desc}." if risk_desc else f"{desc_score}. {desc_trend}{confluence_desc}."
    # Clean double periods
    description = description.replace("..", ".")

    # Append historical accuracy info (only if meaningful sample and non-zero)
    if historical_accuracy and historical_accuracy.get("win_rate") is not None:
        wr = historical_accuracy["win_rate"]
        ss = historical_accuracy.get("sample_size", 0)
        if wr > 0 and ss >= 10:
            description += f" Historicamente, análises similares tiveram {wr:.0f}% de acerto ({ss} amostras)."

    # 6. Alignment
    alignment, alignment_label = _compute_alignment(
        final_rec, signals_bullish, signals_bearish, confluence_data, regime_analysis
    )

    # Key drivers and risk warnings
    key_drivers = signals_bullish[:3] if signals_bullish else []
    risk_warnings = (signals_bearish[:2] + risk_factors[:1]) if signals_bearish else risk_factors[:3]

    return {
        "title": title,
        "description": description,
        "conviction": conviction,
        "recommendation": final_rec,
        "stars": final_stars,
        "trendStrength": trend_strength,
        "keyDrivers": key_drivers,
        "riskWarnings": risk_warnings[:3],
        "alignment": alignment,
        "alignmentLabel": alignment_label,
        "historical_accuracy": historical_accuracy,
    }


def _get_main_driver(score: int, category_scores: dict) -> str:
    """Returns the name of the category with the highest absolute score."""
    if not category_scores:
        return "indicadores técnicos"

    best_cat = ""
    best_val = -1
    for cat, val in category_scores.items():
        if isinstance(val, (int, float)) and abs(val) > best_val:
            best_val = abs(val)
            best_cat = cat

    return CATEGORY_LABELS.get(best_cat, best_cat) if best_cat else "indicadores técnicos"


def _compute_alignment(
    recommendation: str,
    signals_bullish: list[str],
    signals_bearish: list[str],
    confluence_data: Optional[dict],
    regime_analysis: Optional[dict],
) -> tuple[str, str]:
    """Calculates alignment from the available sources."""
    agreeing = 0
    sources = 0

    is_buy = recommendation == "COMPRA"
    is_sell = recommendation in ("VENDA", "EVITAR")

    # Confluence dimension
    if confluence_data:
        sources += 1
        direction = confluence_data.get("direction", "")
        if (direction == "BULLISH" and is_buy) or (direction == "BEARISH" and is_sell):
            agreeing += 1
        elif direction == "MIXED":
            agreeing += 0.5

    # Signals dimension
    total = len(signals_bullish) + len(signals_bearish)
    if total > 0:
        sources += 1
        ratio = len(signals_bullish) / total
        if (ratio > 0.5 and is_buy) or (ratio < 0.5 and is_sell):
            agreeing += 1
        elif ratio == 0.5:
            agreeing += 0.5

    # Regime dimension
    if regime_analysis:
        regime_type = regime_analysis.get("type", "")
        sources += 1
        if regime_type in ("TRENDING_UP",) and is_buy:
            agreeing += 1
        elif regime_type in ("TRENDING_DOWN",) and is_sell:
            agreeing += 1
        elif regime_type in ("RANGING", "MEAN_REVERTING"):
            agreeing += 0.5

    ratio = agreeing / sources if sources > 0 else 1
    if ratio >= 0.85:
        alignment = "ALIGNED"
    elif ratio >= 0.6:
        alignment = "MOSTLY_ALIGNED"
    elif ratio >= 0.4:
        alignment = "DIVERGENT"
    else:
        alignment = "CONFLICTING"

    return alignment, ALIGNMENT_LABELS[alignment]
