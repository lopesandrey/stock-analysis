"""
Composite Scoring - Combines Technical Score + Fundamental Analysis

Integrates the fundamental analysis into the buy/sell decision,
with adaptive weights based on the timeframe.

Short timeframes (15min, 1h) -> more technical weight
Long timeframes (1d, 1w) -> more fundamental weight
"""

from typing import Dict, Optional, List
from dataclasses import dataclass, field


# Weights by timeframe: (technical_weight, fundamental_weight)
TIMEFRAME_WEIGHTS = {
    "15m": (0.90, 0.10),
    "1h":  (0.85, 0.15),
    "1d":  (0.65, 0.35),
    "1wk": (0.50, 0.50),
}

# Bonus/penalty for fundamental flags
FLAG_MODIFIERS = {
    # Positive flags (score bonus)
    "QUALITY":       +5,
    "UNDERVALUED":   +8,
    "HIGH_DIVIDEND": +3,
    # Negative flags (score penalty)
    "VALUE_TRAP":      -5,
    "DIVIDEND_TRAP":   -3,
    "HIGH_LEVERAGE":   -5,
    "NEGATIVE_EQUITY": -8,
    "LOW_LIQUIDITY":   -3,
    # Neutral flags
    "GROWTH_EXPENSIVE": -2,
}


@dataclass
class CompositeResult:
    """Result of the composite scoring."""
    technical_score: int
    fundamental_score: Optional[int]
    composite_score: int
    technical_weight: float
    fundamental_weight: float
    flag_modifier: int
    flags_applied: List[str] = field(default_factory=list)
    recommendation: str = "AGUARDAR"
    stars: int = 3
    has_fundamental: bool = False


def calculate_composite_score(
    technical_score: int,
    fundamental_data: Optional[Dict] = None,
    interval: str = "1d",
) -> CompositeResult:
    """
    Calculates the composite score combining technical + fundamental.

    The fundamental score acts as a quality filter:
    - Stocks with good fundamentals receive a bonus
    - Stocks with poor fundamentals receive a penalty
    - The fundamental weight depends on the timeframe

    Args:
        technical_score: Technical score (0-100) from the base + advanced system
        fundamental_data: Dict with fundamental scores and flags (optional)
        interval: Timeframe of the analysis

    Returns:
        CompositeResult with the composite score and details
    """
    # Get the timeframe weights
    tech_weight, fund_weight = TIMEFRAME_WEIGHTS.get(interval, (0.65, 0.35))

    # If there is no fundamental data, use only the technical score
    if not fundamental_data or not fundamental_data.get("scores"):
        return CompositeResult(
            technical_score=technical_score,
            fundamental_score=None,
            composite_score=technical_score,
            technical_weight=1.0,
            fundamental_weight=0.0,
            flag_modifier=0,
            has_fundamental=False,
            recommendation=_score_to_recommendation(technical_score),
            stars=_score_to_stars(technical_score),
        )

    # Extract the total fundamental score
    scores = fundamental_data.get("scores", {})
    fundamental_score = scores.get("total", 50)

    # Calculate the flag modifier
    flags = fundamental_data.get("flags", [])
    flag_modifier = 0
    flags_applied = []

    for flag in flags:
        code = flag.get("code", "") if isinstance(flag, dict) else ""
        modifier = FLAG_MODIFIERS.get(code, 0)
        if modifier != 0:
            flag_modifier += modifier
            flags_applied.append(f"{code}: {modifier:+d}")

    # Limit the flag modifier
    flag_modifier = max(-15, min(15, flag_modifier))

    # Calculate the composite score
    composite = int(
        technical_score * tech_weight +
        fundamental_score * fund_weight +
        flag_modifier
    )
    composite = max(0, min(100, composite))

    recommendation = _score_to_recommendation(composite)
    stars = _score_to_stars(composite)

    return CompositeResult(
        technical_score=technical_score,
        fundamental_score=fundamental_score,
        composite_score=composite,
        technical_weight=tech_weight,
        fundamental_weight=fund_weight,
        flag_modifier=flag_modifier,
        flags_applied=flags_applied,
        recommendation=recommendation,
        stars=stars,
        has_fundamental=True,
    )


def _score_to_recommendation(score: int) -> str:
    """Converts a score into a normalized recommendation (uses calibrated thresholds)."""
    try:
        from analysis.calibration import get_calibrated_thresholds
        th = get_calibrated_thresholds()
    except Exception:
        th = {}
    buy_th = th.get("buy_threshold", 55)
    hold_th = th.get("hold_threshold", 38)
    if score >= buy_th:
        return "COMPRA"
    elif score >= hold_th:
        return "AGUARDAR"
    else:
        return "EVITAR"


def _score_to_stars(score: int) -> int:
    """Converts a score into stars (uses calibrated thresholds)."""
    try:
        from analysis.calibration import get_calibrated_thresholds
        th = get_calibrated_thresholds()
    except Exception:
        th = {}
    if score >= th.get("stars_5_threshold", 65):
        return 5
    elif score >= th.get("stars_4_threshold", 55):
        return 4
    elif score >= th.get("stars_3_threshold", 45):
        return 3
    elif score >= th.get("stars_2_threshold", 38):
        return 2
    else:
        return 1
