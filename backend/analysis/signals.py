"""
Trading Signal Generation
"""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class SignalResult:
    """Result of the signal generation."""
    action: str  # "COMPRA" (buy), "VENDA" (sell), "AGUARDAR" (wait)
    entry_price: float
    stop_loss: float
    target1: float
    target2: float
    risk_reward: float
    time_estimate: str
    confidence: int
    bullish_signals: List[str] = field(default_factory=list)
    bearish_signals: List[str] = field(default_factory=list)
    neutral_signals: List[str] = field(default_factory=list)


def calculate_targets_and_stops(current_price: float, atr: float, trend: str,
                                rsi: float, nearest_support: float,
                                nearest_resistance: float) -> Dict:
    """
    Calculates targets and stops based on ATR and S/R levels.
    
    Args:
        current_price: Current price
        atr: Average True Range
        trend: Trend direction
        rsi: Current RSI
        nearest_support: Nearest support
        nearest_resistance: Nearest resistance
    
    Returns:
        Dict with stop_loss, target1, target2
    """
    # Stop loss based on ATR and support
    atr_stop = current_price - (atr * 2)
    support_stop = nearest_support * 0.98 if nearest_support else atr_stop
    stop_loss = max(atr_stop, support_stop)
    
    # Targets based on ATR and resistance
    if rsi > 70:
        # Overbought - conservative targets
        target1 = current_price + (atr * 1)
        target2 = current_price + (atr * 1.5)
    elif trend == "ALTA":
        # Uptrend - more aggressive targets
        target1 = current_price + (atr * 2)
        target2 = min(current_price + (atr * 3), 
                     nearest_resistance * 1.02 if nearest_resistance else current_price + (atr * 3))
    else:
        # Conservative
        target1 = current_price + (atr * 1.5)
        target2 = current_price + (atr * 2.5)
    
    # Percentage calculations
    gain_pct1 = ((target1 - current_price) / current_price) * 100
    gain_pct2 = ((target2 - current_price) / current_price) * 100
    loss_pct = ((current_price - stop_loss) / current_price) * 100
    
    risk_reward = gain_pct1 / loss_pct if loss_pct > 0 else 0
    
    return {
        "stop_loss": round(stop_loss, 2),
        "target1": round(target1, 2),
        "target2": round(target2, 2),
        "gain_pct1": round(gain_pct1, 1),
        "gain_pct2": round(gain_pct2, 1),
        "loss_pct": round(loss_pct, 1),
        "risk_reward": round(risk_reward, 2),
    }


def estimate_time(trend: str, adx: float, volatility: float) -> str:
    """
    Estimates the time to reach the target.
    
    Args:
        trend: Trend direction
        adx: Trend strength
        volatility: Volatility
    
    Returns:
        Estimate in days
    """
    # Base days by volatility
    if volatility > 3:
        base_days = 5
    elif volatility > 2:
        base_days = 10
    else:
        base_days = 15
    
    # Adjust by trend strength
    if adx > 40:
        base_days = int(base_days * 0.7)
    elif adx < 20:
        base_days = int(base_days * 1.5)
    
    # Adjust by direction
    if trend == "LATERAL":
        base_days += 10
    
    return f"{base_days}-{base_days + 5} dias"


def generate_signals(indicators: Dict, score_result: 'ScoreResult',
                     patterns: List[Dict] = None) -> SignalResult:
    """
    Generates trading signals based on all indicators.
    
    Args:
        indicators: Dict with all indicators
        score_result: Result of the score calculation
        patterns: Candlestick patterns
    
    Returns:
        SignalResult with the complete recommendation
    """
    if patterns is None:
        patterns = []
    
    current_price = indicators.get("currentPrice", 0)
    atr = indicators.get("atr", 1)
    rsi = indicators.get("rsi", 50)
    adx = indicators.get("adx", 20)
    volatility = indicators.get("volatility", 2)
    
    # Determine trend
    plus_di = indicators.get("plusDI", 25)
    minus_di = indicators.get("minusDI", 25)
    sma20 = indicators.get("sma20", current_price)
    sma50 = indicators.get("sma50", current_price)
    
    if plus_di > minus_di and current_price > sma20:
        trend = "ALTA"
    elif minus_di > plus_di and current_price < sma20:
        trend = "BAIXA"
    else:
        trend = "LATERAL"
    
    # Calculate targets and stops
    targets = calculate_targets_and_stops(
        current_price, atr, trend, rsi,
        indicators.get("nearestSupport"),
        indicators.get("nearestResistance"),
    )
    
    # Estimate time
    time_estimate = estimate_time(trend, adx, volatility)
    
    # Classify signals
    bullish_signals: List[str] = []
    bearish_signals: List[str] = []
    neutral_signals: List[str] = []
    
    # RSI
    if rsi > 70:
        bearish_signals.append(f"RSI sobrecomprado: {rsi:.1f}")
    elif rsi < 30:
        bullish_signals.append(f"RSI sobrevendido: {rsi:.1f}")
    else:
        neutral_signals.append(f"RSI neutro: {rsi:.1f}")
    
    # MFI
    mfi = indicators.get("mfi", 50)
    if mfi > 80:
        bearish_signals.append(f"MFI sobrecomprado: {mfi:.1f}")
    elif mfi < 20:
        bullish_signals.append(f"MFI sobrevendido: {mfi:.1f}")
    
    # ADX and Direction
    if adx >= 25:
        if plus_di > minus_di:
            bullish_signals.append(f"Tendência de alta forte (ADX: {adx:.1f})")
        else:
            bearish_signals.append(f"Tendência de baixa forte (ADX: {adx:.1f})")
    else:
        neutral_signals.append(f"Tendência fraca (ADX: {adx:.1f})")
    
    # MACD
    macd = indicators.get("macd", 0)
    macd_signal = indicators.get("macdSignal", 0)
    if macd > macd_signal:
        bullish_signals.append("MACD acima do sinal")
    elif macd < macd_signal:
        bearish_signals.append("MACD abaixo do sinal")
    
    # Golden/Death Cross
    if sma20 > sma50:
        bullish_signals.append("Golden Cross (SMA20 > SMA50)")
    else:
        bearish_signals.append("Death Cross (SMA20 < SMA50)")
    
    # SMA200
    sma200 = indicators.get("sma200", sma50)
    if current_price > sma200:
        bullish_signals.append("Acima da SMA200 (tendência longo prazo positiva)")
    else:
        bearish_signals.append("Abaixo da SMA200 (tendência longo prazo negativa)")
    
    # OBV
    obv_trend = indicators.get("obvTrend", "NEUTRAL")
    if obv_trend == "BULLISH":
        bullish_signals.append("OBV em tendência de alta")
    elif obv_trend == "BEARISH":
        bearish_signals.append("OBV em tendência de baixa")
    
    # Divergences
    if indicators.get("obvDivergence", False):
        bearish_signals.append("Divergência de OBV detectada")
    
    rsi_div = indicators.get("rsiDivergence", "NONE")
    if rsi_div == "BULLISH":
        bullish_signals.append("Divergência de alta no RSI")
    elif rsi_div == "BEARISH":
        bearish_signals.append("Divergência de baixa no RSI")
    
    # Bollinger Bands
    bb_upper = indicators.get("bbUpper", current_price)
    bb_lower = indicators.get("bbLower", current_price)
    bb_range = bb_upper - bb_lower
    if bb_range > 0:
        bb_position = ((current_price - bb_lower) / bb_range) * 100
    else:
        bb_position = 50
    
    if bb_position > 95:
        bearish_signals.append("Preço acima da Banda Superior de Bollinger")
    elif bb_position < 5:
        bullish_signals.append("Preço abaixo da Banda Inferior de Bollinger")
    
    # Candlestick patterns
    for pattern in patterns:
        pattern_type = pattern.get("type", "NEUTRAL")
        name = pattern.get("name", "")
        if pattern_type == "BULLISH":
            bullish_signals.append(f"Padrão {name}")
        elif pattern_type == "BEARISH":
            bearish_signals.append(f"Padrão {name}")
    
    # Distance from the averages
    dist_sma20 = indicators.get("distSma20", 0)
    if dist_sma20 > 15:
        bearish_signals.append(f"Preço muito esticado ({dist_sma20:.1f}% acima SMA20)")
    elif dist_sma20 < -10:
        bullish_signals.append(f"Preço em desconto ({abs(dist_sma20):.1f}% abaixo SMA20)")
    
    # Recent returns
    return_20d = indicators.get("return20d", 0)
    if return_20d > 20:
        bearish_signals.append(f"Rally de {return_20d:.1f}% em 20 dias - risco de correção")
    elif return_20d < -15:
        bullish_signals.append(f"Queda de {abs(return_20d):.1f}% em 20 dias - possível reversão")
    
    return SignalResult(
        action=score_result.recommendation,
        entry_price=current_price,
        stop_loss=targets["stop_loss"],
        target1=targets["target1"],
        target2=targets["target2"],
        risk_reward=targets["risk_reward"],
        time_estimate=time_estimate,
        confidence=score_result.confidence,
        bullish_signals=bullish_signals,
        bearish_signals=bearish_signals,
        neutral_signals=neutral_signals,
    )
