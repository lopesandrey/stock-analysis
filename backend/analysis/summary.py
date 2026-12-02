"""
Summary Generator - Simplified Summary for the User

Translates the entire complex technical analysis into a clear, actionable summary.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class TradeSuggestion:
    """Trade suggestion."""
    action: str  # "BUY", "SELL", "HOLD", "AVOID"
    entry_zone: List[float]
    targets: List[float]
    stop_loss: float
    risk_reward: float
    position_size: str  # "FULL", "REDUCED", "MINIMAL"
    confidence: str


def calculate_entry_zone(current_price: float, volume_profile: Dict,
                         structure_analysis: Dict) -> List[float]:
    """
    Calculates the ideal entry zone.
    
    Args:
        current_price: Current price
        volume_profile: Volume profile analysis
        structure_analysis: Structure analysis
    
    Returns:
        List [entry_min, entry_max]
    """
    poc = volume_profile.get("poc", current_price)
    val = volume_profile.get("val", current_price * 0.98)
    
    # Structure levels
    key_levels = structure_analysis.get("key_levels", {})
    last_swing_low = key_levels.get("last_swing_low", current_price * 0.97)
    
    # Entry zone based on confluence
    structure_type = structure_analysis.get("structure_type", "RANGING")
    
    if structure_type == "BULLISH":
        # In an uptrend, entry on the pullback
        entry_low = max(val, last_swing_low)
        entry_high = poc
    elif structure_type == "BEARISH":
        # In a downtrend, do not suggest buying
        entry_low = current_price * 0.95
        entry_high = current_price * 0.97
    else:
        # Sideways - entry at the bottom of the range
        entry_low = val
        entry_high = poc
    
    return [round(entry_low, 2), round(entry_high, 2)]


def calculate_targets(current_price: float, volume_profile: Dict,
                      fvg_analysis: Dict, liquidity_analysis: Dict,
                      structure_analysis: Dict) -> List[float]:
    """
    Calculates price targets.
    
    Args:
        current_price: Current price
        volume_profile: Volume profile analysis
        fvg_analysis: FVG analysis
        liquidity_analysis: Liquidity analysis
        structure_analysis: Structure analysis
    
    Returns:
        List of sorted targets
    """
    targets: List[float] = []
    
    # VAH as the first target if above the price
    vah = volume_profile.get("vah", 0)
    if vah > current_price:
        targets.append(vah)
    
    # Unfilled bearish FVG as a target (resistance that may be tested)
    nearest_bearish_fvg = fvg_analysis.get("nearest_bearish")
    if nearest_bearish_fvg and nearest_bearish_fvg.get("bottom", 0) > current_price:
        targets.append(nearest_bearish_fvg["bottom"])
    
    # Liquidity zone above as the final target
    zones_above = liquidity_analysis.get("zones_above", [])
    if zones_above:
        # First liquidity zone
        targets.append(zones_above[0])
    
    # Previous swing high as a target
    key_levels = structure_analysis.get("key_levels", {})
    last_swing_high = key_levels.get("last_swing_high", 0)
    if last_swing_high > current_price:
        targets.append(last_swing_high)
    
    # Remove duplicates and sort
    targets = list(set(t for t in targets if t > current_price))
    targets.sort()
    
    # Return the top 3 targets
    return [round(t, 2) for t in targets[:3]]


def calculate_stop_loss(current_price: float, structure_analysis: Dict,
                        volume_profile: Dict, liquidity_analysis: Dict,
                        atr: float) -> float:
    """
    Calculates the ideal stop loss.
    
    Args:
        current_price: Current price
        structure_analysis: Structure analysis
        volume_profile: Volume profile analysis
        liquidity_analysis: Liquidity analysis
        atr: Average True Range
    
    Returns:
        Stop loss price
    """
    # Option 1: Below the last swing low
    key_levels = structure_analysis.get("key_levels", {})
    last_swing_low = key_levels.get("last_swing_low", current_price * 0.95)
    
    # Option 2: Below the VAL
    val = volume_profile.get("val", current_price * 0.96)
    
    # Option 3: Below the nearest liquidity zone
    nearest_below = liquidity_analysis.get("nearest_below")
    liquidity_stop = nearest_below if nearest_below else current_price * 0.94
    
    # Option 4: Based on ATR (1.5x ATR)
    atr_stop = current_price - (atr * 1.5)
    
    # Choose the most appropriate stop
    # Prioritize technical levels, but not too far away
    stops = [last_swing_low, val, liquidity_stop, atr_stop]
    
    # Filter reasonable stops (between 2% and 8% of the price)
    reasonable_stops = [s for s in stops if s > 0 and 
                        0.92 <= s / current_price <= 0.98]
    
    if reasonable_stops:
        # Choose the highest stop (lowest risk) that still makes sense
        stop = max(reasonable_stops) * 0.995  # 0.5% margin
    else:
        # Fallback: 3% below
        stop = current_price * 0.97
    
    return round(stop, 2)


def calculate_risk_reward(entry: float, target: float, stop: float) -> float:
    """
    Calculates the risk/reward ratio.
    
    Args:
        entry: Entry price
        target: Target price
        stop: Stop loss price
    
    Returns:
        R:R ratio
    """
    risk = entry - stop
    reward = target - entry
    
    if risk <= 0:
        return 0
    
    return round(reward / risk, 2)


def generate_trade_suggestion(current_price: float,
                               structure_analysis: Dict,
                               regime_analysis: Dict,
                               volume_profile: Dict,
                               liquidity_analysis: Dict,
                               fvg_analysis: Dict,
                               advanced_score: int,
                               atr: float,
                               historical_context: Optional[Dict] = None) -> TradeSuggestion:
    """
    Generates the complete trade suggestion.
    
    Args:
        current_price: Current price
        structure_analysis: Structure analysis
        regime_analysis: Regime analysis
        volume_profile: Volume profile analysis
        liquidity_analysis: Liquidity analysis
        fvg_analysis: FVG analysis
        advanced_score: Advanced final score
        atr: Current ATR
    
    Returns:
        TradeSuggestion with all parameters
    """
    # Determine action based on the score and analyses
    regime_type = regime_analysis.get("type", "RANGING")
    structure_type = structure_analysis.get("structure_type", "RANGING")
    stop_hunt = liquidity_analysis.get("stop_hunt_detected", False)
    stop_hunt_dir = liquidity_analysis.get("stop_hunt_direction", "")
    
    # Determine action
    if advanced_score >= 65 and structure_type == "BULLISH":
        action = "BUY"
    elif advanced_score >= 60 and stop_hunt and stop_hunt_dir == "BULLISH":
        action = "BUY"
    elif advanced_score >= 55 and regime_type == "TRENDING_UP":
        action = "BUY"
    elif advanced_score < 40 or structure_type == "BEARISH":
        action = "AVOID"
    else:
        action = "HOLD"
    
    # Calculate trade parameters
    entry_zone = calculate_entry_zone(current_price, volume_profile, structure_analysis)
    targets = calculate_targets(current_price, volume_profile, fvg_analysis, 
                                 liquidity_analysis, structure_analysis)
    stop_loss = calculate_stop_loss(current_price, structure_analysis, 
                                     volume_profile, liquidity_analysis, atr)
    
    # Calculate R:R using the average entry and the first target
    entry_avg = sum(entry_zone) / 2 if entry_zone else current_price
    first_target = targets[0] if targets else current_price * 1.05
    risk_reward = calculate_risk_reward(entry_avg, first_target, stop_loss)
    
    # Position size based on the regime
    position_modifier = regime_analysis.get("position_size_modifier", 1.0)
    if position_modifier >= 0.8:
        position_size = "FULL"
    elif position_modifier >= 0.5:
        position_size = "REDUCED"
    else:
        position_size = "MINIMAL"

    # Downgrade position_size if the history is poor
    if historical_context:
        hist_wr = historical_context.get("win_rate")
        hist_sample = historical_context.get("sample_size", 0)
        if hist_wr is not None and hist_wr < 40 and hist_sample >= 10:
            if position_size == "FULL":
                position_size = "REDUCED"
            elif position_size == "REDUCED":
                position_size = "MINIMAL"
    
    # Confidence
    if advanced_score >= 70 and risk_reward >= 2:
        confidence = "ALTA"
    elif advanced_score >= 55 and risk_reward >= 1.5:
        confidence = "MÉDIA"
    else:
        confidence = "BAIXA"
    
    return TradeSuggestion(
        action=action,
        entry_zone=entry_zone,
        targets=targets if targets else [round(current_price * 1.05, 2)],
        stop_loss=stop_loss,
        risk_reward=risk_reward,
        position_size=position_size,
        confidence=confidence
    )


def generate_user_summary(symbol: str,
                          current_price: float,
                          advanced_score: int,
                          recommendation: Dict,
                          trade_suggestion: TradeSuggestion,
                          structure_analysis: Dict,
                          regime_analysis: Dict,
                          confluence_factors: List[str],
                          risk_factors: List[str],
                          historical_context: Optional[Dict] = None) -> str:
    """
    Generates the complete summary in plain language.
    
    Args:
        symbol: Asset symbol
        current_price: Current price
        advanced_score: Final score
        recommendation: Final recommendation
        trade_suggestion: Trade suggestion
        structure_analysis: Structure analysis
        regime_analysis: Regime analysis
        confluence_factors: Positive factors
        risk_factors: Risk factors
    
    Returns:
        Formatted summary string
    """
    stars = recommendation.get("stars", 3)
    rec = recommendation.get("recommendation", "AGUARDAR")
    
    # Star emojis
    stars_str = "⭐" * stars + "☆" * (5 - stars)
    
    # Recommendation emoji
    rec_emojis = {
        "COMPRA_FORTE": "✅✅",
        "COMPRA": "✅",
        "COMPRA_OPORTUNIDADE": "🎯",
        "ATENÇÃO_COMPRA": "🔄",
        "AGUARDAR": "⏸️",
        "CAUTELA": "⚠️",
        "ATENÇÃO_VENDA": "🔴",
        "EVITAR": "🚫"
    }
    rec_emoji = rec_emojis.get(rec, "📊")
    
    # Build summary
    lines = []
    
    # Header
    lines.append(f"📊 {symbol} - Score: {advanced_score}/100 {stars_str}")
    lines.append("")
    
    # Recommendation
    rec_text = rec.replace("_", " ").title()
    lines.append(f"{rec_emoji} {rec_text}")
    lines.append("")
    
    # Structure and Regime
    structure_type = structure_analysis.get("structure_type", "RANGING")
    structure_emoji = {"BULLISH": "📈", "BEARISH": "📉", "RANGING": "↔️"}.get(structure_type, "📊")
    recent_structure = structure_analysis.get("recent_structure", [])
    structure_seq = " → ".join(recent_structure[-4:]) if recent_structure else "N/A"
    
    lines.append(f"{structure_emoji} Estrutura: {structure_type} ({structure_seq})")
    
    regime_type = regime_analysis.get("type", "RANGING")
    regime_emoji = {"TRENDING_UP": "📈", "TRENDING_DOWN": "📉", "RANGING": "↔️", "VOLATILE": "⚡"}.get(regime_type, "📊")
    lines.append(f"{regime_emoji} Regime: {regime_type.replace('_', ' ').title()}")
    lines.append("")
    
    # Trade Suggestion
    if trade_suggestion.action in ["BUY", "COMPRA"]:
        lines.append(f"💰 Entrada: R$ {trade_suggestion.entry_zone[0]:.2f} - {trade_suggestion.entry_zone[1]:.2f}")
        
        for i, target in enumerate(trade_suggestion.targets[:3], 1):
            lines.append(f"🎯 Alvo {i}: R$ {target:.2f}")
        
        lines.append(f"🛑 Stop Loss: R$ {trade_suggestion.stop_loss:.2f}")
        lines.append(f"📐 Risco/Recompensa: {trade_suggestion.risk_reward}:1")
        lines.append(f"📊 Tamanho: {trade_suggestion.position_size}")
        lines.append("")
    
    # Positive Factors
    if confluence_factors:
        lines.append("✅ Pontos Positivos:")
        for factor in confluence_factors[:3]:
            lines.append(f"   {factor}")
        lines.append("")
    
    # Risk Factors
    if risk_factors:
        lines.append("⚠️ Pontos de Atenção:")
        for factor in risk_factors[:3]:
            lines.append(f"   {factor}")
        lines.append("")

    # Historical performance
    if historical_context:
        hist_wr = historical_context.get("win_rate")
        hist_avg = historical_context.get("avg_return")
        hist_n = historical_context.get("sample_size", 0)
        if hist_wr is not None and hist_n >= 10 and hist_wr > 0:
            lines.append(f"📜 Histórico: {hist_wr:.0f}% de acerto em {hist_n} análises similares")
            if hist_avg is not None:
                lines.append(f"   Retorno médio: {hist_avg:+.2f}%")
            lines.append("")
    
    # Override note
    override_note = recommendation.get("override_note")
    if override_note:
        lines.append(f"📝 Nota: {override_note}")
    
    return "\n".join(lines)


def generate_compact_summary(symbol: str, advanced_score: int,
                              recommendation: Dict,
                              trade_suggestion: TradeSuggestion) -> str:
    """
    Generates a compact one-line summary.
    
    Returns:
        One-line summary string
    """
    rec = recommendation.get("recommendation", "AGUARDAR")
    stars = recommendation.get("stars", 3)
    
    if trade_suggestion.action == "BUY":
        return (f"📊 {symbol}: {advanced_score}/100 {'⭐'*stars} | "
                f"Entrada: R${trade_suggestion.entry_zone[0]:.2f}-{trade_suggestion.entry_zone[1]:.2f} | "
                f"Alvo: R${trade_suggestion.targets[0]:.2f} | "
                f"Stop: R${trade_suggestion.stop_loss:.2f} | "
                f"R:R {trade_suggestion.risk_reward}:1")
    else:
        return (f"📊 {symbol}: {advanced_score}/100 {'⭐'*stars} | "
                f"{rec.replace('_', ' ').title()} | "
                f"Preço: R${trade_suggestion.entry_zone[1]:.2f}")
