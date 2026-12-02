"""
Multi-Timeframe Confluence - Cross-references signals from multiple timeframes

Analyzes the same stock on 15m, 1h and 1d simultaneously and calculates
the degree of alignment between the timeframes. The more aligned,
the more reliable the signal.

Scoring:
- 3 aligned timeframes: +8 points (strong signal)
- 2 aligned timeframes: +3 points (moderate signal)
- Full divergence: -5 points (conflict)
"""

from typing import Dict, List, Optional


TIMEFRAMES = ["15m", "1h", "1d"]

TIMEFRAME_LABELS = {
    "15m": "Curto Prazo (15m)",
    "1h": "Médio Prazo (1h)",
    "1d": "Longo Prazo (1d)",
}

# Labels relative to the timeframe selected by the user
RELATIVE_LABELS = {
    "15m": {
        "15m": "Seu Timeframe (15m)",
        "1h": "Referência (1h)",
        "1d": "Macro (1d)",
    },
    "1h": {
        "15m": "Detalhe (15m)",
        "1h": "Seu Timeframe (1h)",
        "1d": "Referência (1d)",
    },
    "1d": {
        "15m": "Curto Prazo (15m)",
        "1h": "Médio Prazo (1h)",
        "1d": "Seu Timeframe (1d)",
    },
}


def _classify_recommendation(rec: str) -> str:
    """Classifies a recommendation as BULLISH, BEARISH or NEUTRAL."""
    if rec in ("COMPRA",):
        return "BULLISH"
    elif rec in ("EVITAR", "VENDA"):
        return "BEARISH"
    return "NEUTRAL"


def _classify_score(score: int) -> str:
    """Classifies a score into a direction."""
    if score >= 60:
        return "BULLISH"
    elif score <= 40:
        return "BEARISH"
    return "NEUTRAL"


def calculate_mtf_confluence(analyses: Dict[str, Dict], selected_interval: str = "1d") -> Dict:
    """
    Calculates multi-timeframe confluence.

    Args:
        analyses: Dict with key = interval ("15m", "1h", "1d"),
                  value = result of analyze_stock()
        selected_interval: Timeframe selected by the user (for relative labels)

    Returns:
        Dict with:
        - alignment_score: -5 to +8
        - alignment_level: FORTE (strong), MODERADO (moderate), FRACO (weak), DIVERGENTE (divergent)
        - direction: BULLISH, BEARISH, MIXED
        - selected_interval: timeframe selected by the user
        - timeframe_details: details of each timeframe
        - summary: text summary
    """
    details = []
    directions = []

    labels = RELATIVE_LABELS.get(selected_interval, TIMEFRAME_LABELS)

    for tf in TIMEFRAMES:
        analysis = analyses.get(tf)
        if not analysis or not analysis.get("valid"):
            details.append({
                "interval": tf,
                "label": labels.get(tf, TIMEFRAME_LABELS[tf]),
                "available": False,
                "selected": tf == selected_interval,
                "score": None,
                "recommendation": None,
                "direction": None,
                "rsi": None,
                "trend": None,
            })
            continue

        score = analysis.get("score", 50)
        rec = analysis.get("recommendation", "AGUARDAR")
        direction = _classify_score(score)
        directions.append(direction)

        details.append({
            "interval": tf,
            "label": labels.get(tf, TIMEFRAME_LABELS[tf]),
            "available": True,
            "selected": tf == selected_interval,
            "score": score,
            "recommendation": rec,
            "direction": direction,
            "rsi": analysis.get("rsi"),
            "trend": analysis.get("trend"),
            "regime": analysis.get("advancedAnalysis", {}).get("regime", {}).get("type") if analysis.get("advancedAnalysis") else None,
        })

    # Calculate alignment
    available_count = len(directions)
    if available_count == 0:
        return {
            "alignment_score": 0,
            "alignment_level": "INDISPONIVEL",
            "direction": "UNKNOWN",
            "timeframe_details": details,
            "summary": "Dados insuficientes para análise multi-timeframe",
        }

    bullish_count = directions.count("BULLISH")
    bearish_count = directions.count("BEARISH")
    neutral_count = directions.count("NEUTRAL")

    # Determine dominant direction
    if bullish_count > bearish_count and bullish_count > neutral_count:
        dominant = "BULLISH"
    elif bearish_count > bullish_count and bearish_count > neutral_count:
        dominant = "BEARISH"
    else:
        dominant = "MIXED"

    # Calculate alignment score
    if available_count >= 3:
        if bullish_count == 3 or bearish_count == 3:
            alignment_score = 8
            alignment_level = "FORTE"
            summary = f"Todos os 3 timeframes alinhados em {dominant}"
        elif bullish_count == 2 or bearish_count == 2:
            alignment_score = 3
            alignment_level = "MODERADO"
            summary = f"2 de 3 timeframes alinhados em {dominant}"
        elif bullish_count >= 1 and bearish_count >= 1:
            alignment_score = -5
            alignment_level = "DIVERGENTE"
            summary = "Timeframes em conflito - sinais divergentes"
        else:
            alignment_score = 0
            alignment_level = "NEUTRO"
            summary = "Timeframes majoritariamente neutros"
    elif available_count == 2:
        if directions[0] == directions[1] and directions[0] != "NEUTRAL":
            alignment_score = 5
            alignment_level = "MODERADO"
            summary = f"2 timeframes alinhados em {dominant}"
        elif directions[0] != directions[1] and "NEUTRAL" not in directions:
            alignment_score = -3
            alignment_level = "DIVERGENTE"
            summary = "Timeframes em conflito"
        else:
            alignment_score = 0
            alignment_level = "NEUTRO"
            summary = "Alinhamento neutro"
    else:
        alignment_score = 0
        alignment_level = "LIMITADO"
        summary = "Apenas 1 timeframe disponível"

    return {
        "alignment_score": alignment_score,
        "alignment_level": alignment_level,
        "direction": dominant,
        "selected_interval": selected_interval,
        "bullish_count": bullish_count,
        "bearish_count": bearish_count,
        "neutral_count": neutral_count,
        "available_count": available_count,
        "timeframe_details": details,
        "summary": summary,
    }
