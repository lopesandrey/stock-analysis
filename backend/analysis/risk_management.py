"""
Smart Risk Management - Position sizing and risk control

Calculates the ideal position size based on:
- Asset volatility (ATR)
- Analysis confidence score
- Maximum risk per trade (% of capital)
- Distance to the stop loss
- Correlation with other portfolio assets (future)

Provides:
- Position sizing (% of capital)
- Maximum risk in R$
- Loss/gain scenarios
- Simplified Kelly Criterion
"""

from typing import Dict, Optional


def calculate_position_sizing(
    capital: float,
    entry_price: float,
    stop_loss: float,
    target1: float,
    score: int,
    volatility: float = 0,
    atr: float = 0,
    max_risk_pct: float = 2.0,
) -> Dict:
    """
    Calculates smart position sizing.

    Args:
        capital: Total available capital (R$)
        entry_price: Entry price
        stop_loss: Stop loss price
        target1: First target
        score: Analysis score (0-100)
        volatility: Daily volatility (%)
        atr: Average True Range
        max_risk_pct: Maximum risk per trade (% of capital)

    Returns:
        Dict with sizing and risk metrics
    """
    if entry_price <= 0 or stop_loss <= 0 or capital <= 0:
        return _empty_result()

    # Risk per share (distance to stop)
    risk_per_share = abs(entry_price - stop_loss)
    if risk_per_share == 0:
        return _empty_result()

    risk_pct_entry = (risk_per_share / entry_price) * 100

    # Adjust maximum risk based on the confidence score
    adjusted_max_risk = _adjust_risk_by_score(max_risk_pct, score)

    # Maximum risk in R$
    max_risk_value = capital * (adjusted_max_risk / 100)

    # Number of shares
    shares = int(max_risk_value / risk_per_share)
    if shares <= 0:
        shares = 1

    # Position value
    position_value = shares * entry_price
    position_pct = (position_value / capital) * 100

    # Cap at 100% of capital
    if position_value > capital:
        shares = int(capital / entry_price)
        position_value = shares * entry_price
        position_pct = (position_value / capital) * 100

    # Potential gain
    gain_per_share = target1 - entry_price if target1 > entry_price else 0
    potential_gain = shares * gain_per_share
    potential_loss = shares * risk_per_share

    # Risk/Reward
    risk_reward = gain_per_share / risk_per_share if risk_per_share > 0 else 0

    # Simplified Kelly Criterion
    kelly = _calculate_kelly(score, risk_reward)

    # Risk level of the trade
    if risk_pct_entry > 5:
        operation_risk = "ALTO"
    elif risk_pct_entry > 3:
        operation_risk = "MEDIO"
    else:
        operation_risk = "BAIXO"

    # Volatility adjustment
    volatility_warning = None
    if volatility > 3:
        volatility_warning = "Alta volatilidade - considere reduzir posição"
        shares = max(1, int(shares * 0.7))
        position_value = shares * entry_price
        position_pct = (position_value / capital) * 100

    return {
        "shares": shares,
        "position_value": round(position_value, 2),
        "position_pct": round(position_pct, 1),
        "risk_per_share": round(risk_per_share, 2),
        "risk_pct_entry": round(risk_pct_entry, 1),
        "max_risk_pct": round(adjusted_max_risk, 1),
        "max_risk_value": round(max_risk_value, 2),
        "potential_gain": round(potential_gain, 2),
        "potential_loss": round(potential_loss, 2),
        "risk_reward": round(risk_reward, 2),
        "kelly_pct": round(kelly, 1),
        "operation_risk": operation_risk,
        "volatility_warning": volatility_warning,
        "sizing_label": _get_sizing_label(position_pct),
    }


def _adjust_risk_by_score(base_risk: float, score: int) -> float:
    """Adjusts the maximum risk based on the score confidence."""
    if score >= 75:
        return base_risk * 1.2  # More confident, can risk a bit more
    elif score >= 60:
        return base_risk
    elif score >= 45:
        return base_risk * 0.7  # Average score, reduce risk
    else:
        return base_risk * 0.5  # Low score, minimum risk


def _calculate_kelly(score: int, risk_reward: float) -> float:
    """
    Simplified Kelly Criterion.

    f* = (p * b - q) / b
    where: p = probability of winning (estimated from the score), b = payoff ratio, q = 1-p
    """
    if risk_reward <= 0:
        return 0

    # Estimate the success probability based on the score
    win_prob = min(0.8, max(0.2, score / 100))
    loss_prob = 1 - win_prob

    kelly = (win_prob * risk_reward - loss_prob) / risk_reward
    # Use half Kelly (Half Kelly - more conservative)
    kelly = max(0, kelly * 0.5) * 100

    return min(kelly, 25)  # Cap at 25%


def _get_sizing_label(pct: float) -> str:
    """Label for the position size."""
    if pct >= 20:
        return "POSICAO_GRANDE"
    elif pct >= 10:
        return "POSICAO_MEDIA"
    elif pct >= 5:
        return "POSICAO_PEQUENA"
    else:
        return "POSICAO_MINIMA"


def _empty_result() -> Dict:
    return {
        "shares": 0,
        "position_value": 0,
        "position_pct": 0,
        "risk_per_share": 0,
        "risk_pct_entry": 0,
        "max_risk_pct": 0,
        "max_risk_value": 0,
        "potential_gain": 0,
        "potential_loss": 0,
        "risk_reward": 0,
        "kelly_pct": 0,
        "operation_risk": "N/A",
        "volatility_warning": None,
        "sizing_label": "N/A",
    }
