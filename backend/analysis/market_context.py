"""
Market Context Detector - Detects the current market context for a stock.

Classifies the real-time situation to determine the best strategy:
- CRASH: Sharp drop (>8%) with high volume → do NOT buy
- STRONG_SELL: 3-8% drop, broke support → Possible short
- BREAKDOWN: Broke support with volume → Short signal
- PULLBACK_SAUDAVEL: 1-3% drop in an uptrend → Best buy
- CONSOLIDACAO: Low volatility, sideways → Wait for a breakout
- BREAKOUT: Broke resistance with volume → Buy on the pullback
- RALLY: Strong rise with volume → Already expensive, wait for a pullback
- RECUPERACAO: Oversold bounce → Possible entry with confirmation
- SOBREVENDA_EXTREMA: RSI < 25 + sharp drop → Possible reversal
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
import numpy as np


@dataclass
class MarketContext:
    """Result of the context detection."""
    context_type: str
    label: str
    description: str
    severity: str  # "CRITICAL", "WARNING", "NEUTRAL", "POSITIVE"
    can_buy: bool
    can_short: bool
    should_wait: bool
    reasons: List[str] = field(default_factory=list)


# Contexts ordered by detection priority
CONTEXT_MAP = {
    "CRASH": {
        "label": "QUEDA FORTE — AGUARDAR",
        "severity": "CRITICAL",
        "can_buy": False,
        "can_short": True,
        "should_wait": True,
    },
    "STRONG_SELL": {
        "label": "PRESSAO VENDEDORA — CAUTELA",
        "severity": "CRITICAL",
        "can_buy": False,
        "can_short": True,
        "should_wait": True,
    },
    "BREAKDOWN": {
        "label": "ROMPIMENTO DE SUPORTE",
        "severity": "WARNING",
        "can_buy": False,
        "can_short": True,
        "should_wait": True,
    },
    "SOBREVENDA_EXTREMA": {
        "label": "SOBREVENDA EXTREMA — POSSIVEL REVERSAO",
        "severity": "WARNING",
        "can_buy": False,
        "can_short": False,
        "should_wait": True,
    },
    "RALLY": {
        "label": "ALTA FORTE — ESPERAR RECUO",
        "severity": "WARNING",
        "can_buy": False,
        "can_short": False,
        "should_wait": True,
    },
    "BREAKOUT": {
        "label": "ROMPIMENTO DE RESISTENCIA",
        "severity": "POSITIVE",
        "can_buy": True,
        "can_short": False,
        "should_wait": False,
    },
    "PULLBACK_SAUDAVEL": {
        "label": "RECUO EM TENDENCIA DE ALTA",
        "severity": "POSITIVE",
        "can_buy": True,
        "can_short": False,
        "should_wait": False,
    },
    "RECUPERACAO": {
        "label": "POSSIVEL RECUPERACAO",
        "severity": "NEUTRAL",
        "can_buy": True,
        "can_short": False,
        "should_wait": False,
    },
    "CONSOLIDACAO": {
        "label": "LATERALIZADO — AGUARDAR DIRECAO",
        "severity": "NEUTRAL",
        "can_buy": False,
        "can_short": False,
        "should_wait": True,
    },
    "TENDENCIA_ALTA": {
        "label": "TENDENCIA DE ALTA",
        "severity": "POSITIVE",
        "can_buy": True,
        "can_short": False,
        "should_wait": False,
    },
    "TENDENCIA_BAIXA": {
        "label": "TENDENCIA DE BAIXA",
        "severity": "WARNING",
        "can_buy": False,
        "can_short": True,
        "should_wait": True,
    },
}


def detect_market_context(
    current_price: float,
    closes: np.ndarray,
    highs: np.ndarray,
    lows: np.ndarray,
    volumes: np.ndarray,
    rsi: float,
    macd: float,
    macd_signal: float,
    macd_histogram: float,
    adx: float,
    atr: float,
    sma20: float,
    sma50: float,
    sma200: float,
    volume_ratio: float,
    bb_position: float,
    supports: List[float],
    resistances: List[float],
    trend: str,
    interval: str = "1d",
) -> MarketContext:
    """
    Detects the current market context for the stock.

    Analyzes multiple factors to classify the situation and determine
    whether it is time to buy, sell, short or wait.

    The thresholds are scaled by timeframe:
    - 1d: original thresholds (designed for daily variation)
    - 1h: reduced thresholds (~40% of the daily)
    - 15m: reduced thresholds (~15% of the daily)
    """
    reasons = []

    # Candles equivalent to 1 day and 5 days per timeframe
    # 15m: 1 day ≈ 26 candles, 1h: 1 day ≈ 7 candles
    candles_per_day = {"15m": 26, "1h": 7, "1d": 1}
    cpd = candles_per_day.get(interval, 1)
    candles_1d = max(cpd, 2)  # minimum 2 to calculate variation
    candles_5d = 5 * cpd

    # Threshold scale by timeframe
    # Intraday moves are smaller than daily ones
    threshold_scale = {"15m": 0.15, "1h": 0.40, "1d": 1.0}
    scale = threshold_scale.get(interval, 1.0)

    # Scaled thresholds
    crash_1d_thresh = -8 * scale       # 1d: -8%, 1h: -3.2%, 15m: -1.2%
    crash_5d_thresh = -15 * scale      # 1d: -15%, 1h: -6%, 15m: -2.25%
    strong_sell_thresh = -3 * scale    # 1d: -3%, 1h: -1.2%, 15m: -0.45%
    rally_thresh = 5 * scale           # 1d: 5%, 1h: 2%, 15m: 0.75%
    pullback_min = -0.5 * scale
    pullback_max = -5 * scale
    consolidation_thresh = 1.5 * scale
    sobrevenda_5d_thresh = -10 * scale

    # Period labels adapted
    period_1d_label = {"15m": "sessão", "1h": "dia", "1d": "dia"}.get(interval, "dia")
    period_5d_label = {"15m": "5 sessões", "1h": "5 dias", "1d": "5 dias"}.get(interval, "5 dias")

    # Calculate variation over the "last period" (equivalent to 1d)
    if len(closes) >= candles_1d:
        change_1d = ((closes[-1] - closes[-candles_1d]) / closes[-candles_1d]) * 100
    else:
        change_1d = 0

    # Calculate variation over "5 periods" (equivalent to 5d)
    if len(closes) >= candles_5d:
        change_5d = ((closes[-1] - closes[-candles_5d]) / closes[-candles_5d]) * 100
    else:
        change_5d = 0

    # Check whether support was broken
    broke_support = False
    nearest_support = supports[0] if supports else 0
    if nearest_support > 0 and current_price < nearest_support:
        broke_support = True

    # Check whether resistance was broken
    broke_resistance = False
    nearest_resistance = resistances[0] if resistances else 0
    if nearest_resistance > 0 and current_price > nearest_resistance:
        broke_resistance = True

    # Calculate average volume
    avg_volume = float(np.mean(volumes[-20:])) if len(volumes) >= 20 else float(np.mean(volumes))

    # Detect recent reversal candles (last 3 days)
    has_reversal_candle = _detect_reversal_candles(closes, highs, lows, volumes)

    # ========================================
    # DETECTION BY PRIORITY
    # ========================================

    # 1. CRASH: Sharp drop in the period OR cumulative drop, with high volume
    if change_1d < crash_1d_thresh and volume_ratio > 1.5:
        reasons.append(f"Queda de {change_1d:.1f}% no {period_1d_label}")
        reasons.append(f"Volume {volume_ratio:.1f}x acima da media")
        reasons.append("Nao comprar faca caindo — aguardar estabilizacao")
        return _build_context("CRASH", reasons,
                              f"A acao despencou {abs(change_1d):.1f}% com volume {volume_ratio:.1f}x. "
                              f"Movimentos dessa magnitude precisam de tempo para estabilizar.")

    if change_5d < crash_5d_thresh and volume_ratio > 1.3:
        reasons.append(f"Queda acumulada de {change_5d:.1f}% em {period_5d_label}")
        reasons.append(f"Volume {volume_ratio:.1f}x acima da media")
        reasons.append("Queda persistente sugere pressao vendedora forte")
        return _build_context("CRASH", reasons,
                              f"Queda acumulada de {abs(change_5d):.1f}% em {period_5d_label}. "
                              f"Pressao vendedora persistente.")

    # 2. STRONG_SELL: Moderate drop, high volume, negative MACD
    if change_1d < strong_sell_thresh and volume_ratio > 1.5 and macd < macd_signal:
        reasons.append(f"Queda de {change_1d:.1f}% com volume forte")
        reasons.append("MACD confirmando pressao vendedora")
        if broke_support:
            reasons.append(f"Rompeu suporte em R$ {nearest_support:.2f}")
        return _build_context("STRONG_SELL", reasons,
                              f"Queda de {abs(change_1d):.1f}% com volume {volume_ratio:.1f}x e MACD negativo. "
                              f"Pressao vendedora forte.")

    # 3. BREAKDOWN: Broke support with volume
    if broke_support and volume_ratio > 1.3 and current_price < sma20:
        reasons.append(f"Preco abaixo do suporte R$ {nearest_support:.2f}")
        reasons.append(f"Volume confirmando rompimento ({volume_ratio:.1f}x)")
        reasons.append(f"Preco abaixo da SMA20 (R$ {sma20:.2f})")
        return _build_context("BREAKDOWN", reasons,
                              f"Rompimento de suporte em R$ {nearest_support:.2f} com volume. "
                              f"Possivel continuacao de queda.")

    # 4. EXTREME OVERSOLD: RSI < 25 + sharp drop
    if rsi < 25 and change_5d < sobrevenda_5d_thresh:
        reasons.append(f"RSI em {rsi:.0f} (extremamente sobrevendido)")
        reasons.append(f"Queda de {change_5d:.1f}% em {period_5d_label}")
        reasons.append("Possivel reversao, mas precisa de confirmacao")
        return _build_context("SOBREVENDA_EXTREMA", reasons,
                              f"RSI em {rsi:.0f} com queda acumulada de {abs(change_5d):.1f}%. "
                              f"Possivel fundo, mas aguardar candle de reversao.")

    # 5. RALLY: Strong rise with volume
    if change_1d > rally_thresh and volume_ratio > 1.5:
        reasons.append(f"Alta de {change_1d:.1f}% no {period_1d_label}")
        reasons.append(f"Volume {volume_ratio:.1f}x acima da media")
        reasons.append("Evitar comprar apos alta forte — esperar recuo")
        return _build_context("RALLY", reasons,
                              f"Alta de {change_1d:.1f}% com volume. "
                              f"Preco ja subiu muito para entrada segura.")

    # 6. BREAKOUT: Broke resistance with volume and an uptrend
    if broke_resistance and volume_ratio > 1.2 and macd > macd_signal:
        reasons.append(f"Rompeu resistencia em R$ {nearest_resistance:.2f}")
        reasons.append(f"Volume confirmando ({volume_ratio:.1f}x)")
        reasons.append("MACD positivo suporta o rompimento")
        return _build_context("BREAKOUT", reasons,
                              f"Rompimento de resistencia com volume e MACD favoravel. "
                              f"Entrada no pullback ao nivel rompido.")

    # 7. PULLBACK_SAUDAVEL: Pullback in an uptrend
    if (trend == "ALTA" and change_1d < pullback_min and change_1d > pullback_max
            and current_price > sma50 and rsi > 35 and rsi < 60):
        reasons.append(f"Recuo de {abs(change_1d):.1f}% em tendencia de alta")
        reasons.append(f"Preco acima da SMA50 (R$ {sma50:.2f})")
        reasons.append(f"RSI em {rsi:.0f} — momentum saudavel")
        return _build_context("PULLBACK_SAUDAVEL", reasons,
                              f"Pullback de {abs(change_1d):.1f}% em tendencia de alta. "
                              f"Entrada favoravel se suporte segurar.")

    # 8. RECUPERACAO: Oversold bounce with a reversal candle
    if rsi < 35 and has_reversal_candle and change_1d > 0:
        reasons.append(f"RSI se recuperando de sobrevenda ({rsi:.0f})")
        reasons.append("Candle de reversao detectado")
        reasons.append(f"Alta de {change_1d:.1f}% hoje apos queda")
        return _build_context("RECUPERACAO", reasons,
                              f"Sinais iniciais de recuperacao com RSI em {rsi:.0f}. "
                              f"Aguardar confirmacao com volume.")

    # 9. CONSOLIDACAO: Low volatility, no trend
    if adx < 20 and abs(change_1d) < consolidation_thresh and bb_position > 25 and bb_position < 75:
        reasons.append(f"ADX baixo ({adx:.0f}) — sem tendencia definida")
        reasons.append("Volatilidade reduzida")
        reasons.append("Aguardar rompimento para definir direcao")
        return _build_context("CONSOLIDACAO", reasons,
                              f"Mercado lateralizado com ADX em {adx:.0f}. "
                              f"Aguardar rompimento para operar.")

    # 10. TENDENCIA_ALTA: Above the averages with momentum
    if (current_price > sma20 and current_price > sma50
            and macd > macd_signal and rsi > 45 and rsi < 70):
        reasons.append("Preco acima das medias moveis 20 e 50")
        reasons.append("MACD positivo")
        reasons.append(f"RSI em {rsi:.0f} — momentum saudavel")
        return _build_context("TENDENCIA_ALTA", reasons,
                              "Tendencia de alta confirmada com indicadores alinhados.")

    # 11. TENDENCIA_BAIXA: Below the averages with negative momentum
    if (current_price < sma20 and current_price < sma50
            and macd < macd_signal):
        reasons.append("Preco abaixo das medias moveis 20 e 50")
        reasons.append("MACD negativo")
        if rsi < 40:
            reasons.append(f"RSI fraco em {rsi:.0f}")
        return _build_context("TENDENCIA_BAIXA", reasons,
                              "Tendencia de baixa com indicadores negativos.")

    # FALLBACK: Consolidation
    reasons.append("Mercado sem sinal claro")
    reasons.append("Indicadores mistos")
    return _build_context("CONSOLIDACAO", reasons,
                          "Sem contexto definido. Aguardar sinal claro.")


def _detect_reversal_candles(
    closes: np.ndarray,
    highs: np.ndarray,
    lows: np.ndarray,
    volumes: np.ndarray,
) -> bool:
    """Detects reversal candles in the last 3 periods."""
    if len(closes) < 4:
        return False

    for i in range(-3, 0):
        body = abs(closes[i] - closes[i - 1]) if i > -len(closes) else 0
        upper_shadow = highs[i] - max(closes[i], closes[i - 1]) if i > -len(closes) else 0
        lower_shadow = min(closes[i], closes[i - 1]) - lows[i] if i > -len(closes) else 0
        total_range = highs[i] - lows[i]

        if total_range <= 0:
            continue

        # Hammer: small body at the top, long lower wick
        if lower_shadow > body * 2 and upper_shadow < body * 0.5:
            return True

        # Bullish engulfing: current candle engulfs the previous one
        if i > -len(closes) and closes[i] > closes[i - 1]:
            prev_body = abs(closes[i - 1] - closes[i - 2]) if i - 1 > -len(closes) else 0
            curr_body = closes[i] - closes[i - 1]
            if curr_body > prev_body * 1.5 and curr_body > 0:
                return True

    return False


def _build_context(context_type: str, reasons: List[str], description: str) -> MarketContext:
    """Builds the MarketContext object."""
    config = CONTEXT_MAP.get(context_type, CONTEXT_MAP["CONSOLIDACAO"])
    return MarketContext(
        context_type=context_type,
        label=config["label"],
        description=description,
        severity=config["severity"],
        can_buy=config["can_buy"],
        can_short=config["can_short"],
        should_wait=config["should_wait"],
        reasons=reasons,
    )
