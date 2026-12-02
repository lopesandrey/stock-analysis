"""
Confluence Signal Score (CSS) - Measures the direction of most indicators

Instead of adding/subtracting isolated points (where one indicator can dominate),
it counts how many indicators point in the same direction.

7/10 bullish indicators = strong signal, even if 3 are bearish.
Inspired by how real analysts work: "most signals point to X"

This score complements scoring.py and enters as a bonus/penalty
in advanced_scoring.
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass, field


@dataclass
class SignalVote:
    """A vote from an indicator."""
    name: str
    direction: str  # "BULLISH", "BEARISH", "NEUTRAL"
    weight: float = 1.0  # Vote weight (1.0 = normal, 1.5 = strong)
    reason: str = ""


@dataclass
class ConfluenceResult:
    """Result of the confluence analysis."""
    bullish_votes: int
    bearish_votes: int
    neutral_votes: int
    total_votes: int
    confluence_ratio: float  # -1.0 (full bearish) to +1.0 (full bullish)
    confluence_score: int  # -15 to +15 (modifier)
    direction: str  # "BULLISH", "BEARISH", "MIXED"
    strength: str  # "FORTE", "MODERADO", "FRACO" (strong, moderate, weak)
    votes: List[SignalVote] = field(default_factory=list)


def collect_signal_votes(indicators: Dict,
                         structure_analysis: Dict = None,
                         regime_analysis: Dict = None) -> List[SignalVote]:
    """
    Collects votes from all available indicators.

    Each indicator votes BULLISH, BEARISH or NEUTRAL.
    No exaggerated weights - each indicator has an equal voice.

    Args:
        indicators: Dict with technical indicators
        structure_analysis: Structure analysis (optional)
        regime_analysis: Regime analysis (optional)

    Returns:
        List of indicator votes
    """
    votes: List[SignalVote] = []

    # --- 1. RSI ---
    rsi = indicators.get("rsi", 50)
    if rsi < 30:
        votes.append(SignalVote("RSI", "BULLISH", 1.5, f"Sobrevendido ({rsi:.0f})"))
    elif rsi < 40:
        votes.append(SignalVote("RSI", "BULLISH", 1.0, f"Baixo ({rsi:.0f})"))
    elif rsi > 70:
        votes.append(SignalVote("RSI", "BEARISH", 1.5, f"Sobrecomprado ({rsi:.0f})"))
    elif rsi > 60:
        votes.append(SignalVote("RSI", "BEARISH", 1.0, f"Elevado ({rsi:.0f})"))
    else:
        votes.append(SignalVote("RSI", "NEUTRAL", 1.0, f"Neutro ({rsi:.0f})"))

    # --- 2. MACD ---
    macd = indicators.get("macd", 0)
    macd_signal = indicators.get("macdSignal", 0)
    if macd > macd_signal:
        votes.append(SignalVote("MACD", "BULLISH", 1.0, "Acima do sinal"))
    elif macd < macd_signal:
        votes.append(SignalVote("MACD", "BEARISH", 1.0, "Abaixo do sinal"))
    else:
        votes.append(SignalVote("MACD", "NEUTRAL", 1.0, "Cruzando"))

    # --- 3. ADX + Directional ---
    adx = indicators.get("adx", 20)
    plus_di = indicators.get("plusDI", 25)
    minus_di = indicators.get("minusDI", 25)
    if adx >= 25:
        if plus_di > minus_di:
            votes.append(SignalVote("ADX", "BULLISH", 1.5, f"Tendência forte de alta ({adx:.0f})"))
        else:
            votes.append(SignalVote("ADX", "BEARISH", 1.5, f"Tendência forte de baixa ({adx:.0f})"))
    else:
        votes.append(SignalVote("ADX", "NEUTRAL", 1.0, f"Sem tendência ({adx:.0f})"))

    # --- 4. Moving Averages (SMA20 vs SMA50) ---
    sma20 = indicators.get("sma20", 0)
    sma50 = indicators.get("sma50", 0)
    if sma20 > 0 and sma50 > 0:
        if sma20 > sma50:
            votes.append(SignalVote("SMA Cross", "BULLISH", 1.0, "Golden Cross"))
        else:
            votes.append(SignalVote("SMA Cross", "BEARISH", 1.0, "Death Cross"))

    # --- 5. Price vs SMA200 ---
    sma200 = indicators.get("sma200", 0)
    current_price = indicators.get("currentPrice", 0)
    if current_price > 0 and sma200 > 0:
        if current_price > sma200:
            votes.append(SignalVote("SMA200", "BULLISH", 1.0, "Acima da SMA200"))
        else:
            votes.append(SignalVote("SMA200", "BEARISH", 1.0, "Abaixo da SMA200"))

    # --- 6. OBV ---
    obv_trend = indicators.get("obvTrend", "NEUTRAL")
    if obv_trend == "BULLISH":
        votes.append(SignalVote("OBV", "BULLISH", 1.0, "Volume comprando"))
    elif obv_trend == "BEARISH":
        votes.append(SignalVote("OBV", "BEARISH", 1.0, "Volume vendendo"))
    else:
        votes.append(SignalVote("OBV", "NEUTRAL", 1.0, "Volume neutro"))

    # --- 7. Bollinger Bands ---
    bb_position = indicators.get("bbPosition", 50)
    if bb_position < 10:
        votes.append(SignalVote("Bollinger", "BULLISH", 1.0, "Fundo das bandas"))
    elif bb_position > 90:
        votes.append(SignalVote("Bollinger", "BEARISH", 1.0, "Topo das bandas"))
    else:
        votes.append(SignalVote("Bollinger", "NEUTRAL", 1.0, "Meio das bandas"))

    # --- 8. Stochastic ---
    stoch_k = indicators.get("stochK", 50)
    stoch_d = indicators.get("stochD", 50)
    if stoch_k < 20 and stoch_d < 20:
        votes.append(SignalVote("Stochastic", "BULLISH", 1.0, "Sobrevendido"))
    elif stoch_k > 80 and stoch_d > 80:
        votes.append(SignalVote("Stochastic", "BEARISH", 1.0, "Sobrecomprado"))
    else:
        votes.append(SignalVote("Stochastic", "NEUTRAL", 1.0, "Neutro"))

    # --- 9. Market Structure (if available) ---
    if structure_analysis:
        structure_type = structure_analysis.get("structure_type", "RANGING")
        if structure_type == "BULLISH":
            votes.append(SignalVote("Estrutura", "BULLISH", 1.5, "HH + HL"))
        elif structure_type == "BEARISH":
            votes.append(SignalVote("Estrutura", "BEARISH", 1.5, "LH + LL"))
        else:
            votes.append(SignalVote("Estrutura", "NEUTRAL", 1.0, "Lateral"))

    # --- 10. Market Regime (if available) ---
    if regime_analysis:
        regime_type = regime_analysis.get("type", "RANGING")
        if regime_type == "TRENDING_UP":
            votes.append(SignalVote("Regime", "BULLISH", 1.0, "Tendência de alta"))
        elif regime_type == "TRENDING_DOWN":
            votes.append(SignalVote("Regime", "BEARISH", 1.0, "Tendência de baixa"))
        else:
            votes.append(SignalVote("Regime", "NEUTRAL", 1.0, regime_type))

    return votes


def calculate_confluence(votes: List[SignalVote]) -> ConfluenceResult:
    """
    Calculates the confluence score based on the votes.

    The idea is simple: if most indicators point
    in the same direction, there is confluence and the signal is stronger.

    Args:
        votes: List of indicator votes

    Returns:
        ConfluenceResult with the confluence analysis
    """
    if not votes:
        return ConfluenceResult(
            bullish_votes=0, bearish_votes=0, neutral_votes=0,
            total_votes=0, confluence_ratio=0.0, confluence_score=0,
            direction="MIXED", strength="FRACO", votes=[]
        )

    # Count weighted votes
    bullish_weight = sum(v.weight for v in votes if v.direction == "BULLISH")
    bearish_weight = sum(v.weight for v in votes if v.direction == "BEARISH")
    total_weight = bullish_weight + bearish_weight

    bullish_count = sum(1 for v in votes if v.direction == "BULLISH")
    bearish_count = sum(1 for v in votes if v.direction == "BEARISH")
    neutral_count = sum(1 for v in votes if v.direction == "NEUTRAL")

    # Calculate confluence ratio (-1.0 to +1.0)
    if total_weight > 0:
        confluence_ratio = (bullish_weight - bearish_weight) / total_weight
    else:
        confluence_ratio = 0.0

    # Determine direction and strength
    if confluence_ratio > 0.3:
        direction = "BULLISH"
    elif confluence_ratio < -0.3:
        direction = "BEARISH"
    else:
        direction = "MIXED"

    abs_ratio = abs(confluence_ratio)
    if abs_ratio > 0.6:
        strength = "FORTE"
    elif abs_ratio > 0.3:
        strength = "MODERADO"
    else:
        strength = "FRACO"

    # Convert the ratio into a score modifier (-15 to +15)
    confluence_score = int(confluence_ratio * 15)
    confluence_score = max(-15, min(15, confluence_score))

    return ConfluenceResult(
        bullish_votes=bullish_count,
        bearish_votes=bearish_count,
        neutral_votes=neutral_count,
        total_votes=len(votes),
        confluence_ratio=round(confluence_ratio, 3),
        confluence_score=confluence_score,
        direction=direction,
        strength=strength,
        votes=votes,
    )


def analyze_confluence(indicators: Dict,
                       structure_analysis: Dict = None,
                       regime_analysis: Dict = None) -> Dict:
    """
    Main function - analyzes signal confluence.

    Args:
        indicators: Dict with technical indicators
        structure_analysis: Structure analysis (optional)
        regime_analysis: Regime analysis (optional)

    Returns:
        Dict with the confluence result for inclusion in the API
    """
    votes = collect_signal_votes(indicators, structure_analysis, regime_analysis)
    result = calculate_confluence(votes)

    return {
        "confluence_score": result.confluence_score,
        "confluence_ratio": result.confluence_ratio,
        "direction": result.direction,
        "strength": result.strength,
        "bullish_votes": result.bullish_votes,
        "bearish_votes": result.bearish_votes,
        "neutral_votes": result.neutral_votes,
        "total_votes": result.total_votes,
        "votes_detail": [
            {
                "name": v.name,
                "direction": v.direction,
                "weight": v.weight,
                "reason": v.reason,
            }
            for v in result.votes
        ],
    }
