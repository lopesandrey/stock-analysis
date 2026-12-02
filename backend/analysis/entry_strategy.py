"""
Entry Strategy Engine - Generates smart entry, exit and short strategies.

Instead of simply showing "entry = current price", it generates CONDITIONS
that must be met before trading, as a professional would do.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
import numpy as np


@dataclass
class EntryCondition:
    """A condition for entry."""
    trigger: str  # Internal ID
    label: str  # Display text
    met: bool  # Whether the condition is already met
    level: Optional[float] = None  # Associated price level (if applicable)


@dataclass
class EntryZone:
    """Entry zone with a condition."""
    zone_type: str  # "agressiva" (aggressive), "conservadora" (conservative), "segura" (safe)
    price: float
    condition: str  # Description of the condition to enter this zone


@dataclass
class EntryStrategy:
    """Entry strategy (buy)."""
    action: str  # "COMPRAR" (buy), "COMPRA_CONDICIONAL" (conditional buy), "AGUARDAR" (wait), "NAO_OPERAR" (no trade)
    reason: str
    conditions: List[EntryCondition] = field(default_factory=list)
    entry_zones: List[EntryZone] = field(default_factory=list)
    invalidation: str = ""
    conditions_met: int = 0
    conditions_total: int = 0


@dataclass
class ShortStrategy:
    """Short-selling strategy."""
    setup_quality: str  # "FORTE" (strong), "MODERADO" (moderate), "FRACO" (weak), "INVIAVEL" (not viable)
    reason: str
    entry_conditions: List[EntryCondition] = field(default_factory=list)
    entry_zone_min: float = 0
    entry_zone_max: float = 0
    stop_loss: float = 0
    target1: float = 0
    target2: float = 0
    risk_reward: float = 0
    short_squeeze_risk: str = "MEDIO"
    warnings: List[str] = field(default_factory=list)


@dataclass
class ExitStrategy:
    """Exit strategy for someone who already holds a position."""
    trailing_stop: float = 0
    trailing_stop_pct: float = 0
    partial_exit_price: float = 0
    partial_exit_pct: float = 50
    partial_exit_condition: str = ""
    full_exit_price: float = 0
    full_exit_condition: str = ""
    sell_signals: List[str] = field(default_factory=list)
    hold_conditions: List[str] = field(default_factory=list)


@dataclass
class SmartTradePlan:
    """Complete trade plan."""
    context_type: str
    context_label: str
    context_description: str
    context_severity: str
    long_strategy: EntryStrategy
    short_strategy: ShortStrategy
    exit_strategy: ExitStrategy


def generate_smart_trade_plan(
    context_type: str,
    context_label: str,
    context_description: str,
    context_severity: str,
    current_price: float,
    closes: np.ndarray,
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
    score: float,
) -> SmartTradePlan:
    """
    Generates a complete trade plan with long, short and exit strategies.
    """
    # Calculate the daily change
    change_1d = ((closes[-1] - closes[-2]) / closes[-2]) * 100 if len(closes) >= 2 else 0

    # Nearest support and resistance
    nearest_support = _nearest_below(supports, current_price)
    nearest_resistance = _nearest_above(resistances, current_price)
    second_support = _second_below(supports, current_price)

    # Generate each strategy
    long_strat = _generate_long_strategy(
        context_type, current_price, change_1d, rsi, macd, macd_signal,
        macd_histogram, adx, atr, sma20, sma50, sma200, volume_ratio,
        bb_position, nearest_support, second_support, nearest_resistance, trend, score,
    )

    short_strat = _generate_short_strategy(
        context_type, current_price, change_1d, rsi, macd, macd_signal,
        atr, sma20, sma50, volume_ratio, nearest_support, nearest_resistance, trend,
    )

    exit_strat = _generate_exit_strategy(
        context_type, current_price, change_1d, rsi, macd, macd_signal,
        atr, sma20, sma50, volume_ratio, nearest_support, nearest_resistance, trend,
    )

    return SmartTradePlan(
        context_type=context_type,
        context_label=context_label,
        context_description=context_description,
        context_severity=context_severity,
        long_strategy=long_strat,
        short_strategy=short_strat,
        exit_strategy=exit_strat,
    )


# ============================================
# LONG STRATEGY
# ============================================

_ACTION_RANK = {
    "NAO_OPERAR": 0,
    "AGUARDAR": 1,
    "COMPRA_CONDICIONAL": 2,
    "COMPRAR": 3,
}


def _cap_action_by_score(action: str, score: float) -> str:
    """
    Caps the entry action based on the composite score.
    - score < 38 (EVITAR): capped at AGUARDAR
    - score < 55 (AGUARDAR): capped at COMPRA_CONDICIONAL
    - score >= 55: no cap
    """
    if score < 38:
        cap = "AGUARDAR"
    elif score < 55:
        cap = "COMPRA_CONDICIONAL"
    else:
        return action

    if _ACTION_RANK.get(action, 0) > _ACTION_RANK.get(cap, 0):
        return cap
    return action


def _generate_long_strategy(
    context: str,
    price: float,
    change_1d: float,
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
    nearest_support: float,
    second_support: float,
    nearest_resistance: float,
    trend: str,
    score: float,
) -> EntryStrategy:
    """Generates a buy strategy based on the context."""

    conditions: List[EntryCondition] = []

    # Universal conditions that we always check
    cond_above_sma20 = EntryCondition(
        trigger="price_above_sma20",
        label=f"Preco acima da SMA20 (R$ {sma20:.2f})",
        met=price > sma20,
        level=sma20,
    )
    cond_rsi_healthy = EntryCondition(
        trigger="rsi_healthy",
        label=f"RSI entre 30 e 65 (atual: {rsi:.0f})",
        met=30 <= rsi <= 65,
    )
    cond_macd_positive = EntryCondition(
        trigger="macd_above_signal",
        label="MACD acima da linha de sinal",
        met=macd > macd_signal,
    )
    cond_volume_ok = EntryCondition(
        trigger="volume_normal",
        label=f"Volume normalizado (atual: {volume_ratio:.1f}x)",
        met=volume_ratio < 2.0,
    )
    cond_trend_up = EntryCondition(
        trigger="trend_up",
        label="Tendencia de alta confirmada",
        met=trend == "ALTA" and price > sma50,
    )
    cond_rsi_not_oversold = EntryCondition(
        trigger="rsi_exit_oversold",
        label=f"RSI sair da sobrevenda (atual: {rsi:.0f})",
        met=rsi > 30,
    )

    # Strategy by context
    if context in ("CRASH", "STRONG_SELL"):
        # Do NOT buy - define conditions for WAITING
        conditions = [
            cond_rsi_not_oversold,
            cond_above_sma20,
            cond_macd_positive,
            EntryCondition(
                trigger="volume_normalize",
                label=f"Volume de venda cessar (atual: {volume_ratio:.1f}x)",
                met=volume_ratio < 1.3,
            ),
            EntryCondition(
                trigger="reversal_candle",
                label="Candle de reversao no suporte",
                met=False,  # Needs visual confirmation
            ),
            cond_trend_up,
        ]

        zones = []
        if nearest_support > 0:
            zones.append(EntryZone("agressiva", nearest_support,
                                   "Se testar suporte com candle de reversao"))
        zones.append(EntryZone("conservadora", sma20,
                               "Se recuperar a media movel de 20 periodos"))
        if sma50 > 0:
            zones.append(EntryZone("segura", sma50,
                                   "Se retomar tendencia acima da SMA50"))

        met = sum(1 for c in conditions if c.met)
        invalidation = (f"Se perder R$ {second_support:.2f} com volume, "
                        f"nao operar compra") if second_support > 0 else ""

        return EntryStrategy(
            action="NAO_OPERAR",
            reason=f"Queda de {abs(change_1d):.1f}% nao e momento de compra. Aguardar estabilizacao.",
            conditions=conditions,
            entry_zones=zones,
            invalidation=invalidation,
            conditions_met=met,
            conditions_total=len(conditions),
        )

    elif context == "BREAKDOWN":
        conditions = [
            cond_rsi_not_oversold,
            cond_above_sma20,
            cond_macd_positive,
            EntryCondition(
                trigger="reclaim_support",
                label=f"Reconquistar suporte em R$ {nearest_support:.2f}" if nearest_support > 0 else "Reconquistar suporte rompido",
                met=False,
            ),
        ]
        zones = []
        if nearest_support > 0:
            zones.append(EntryZone("conservadora", nearest_support,
                                   "Se reconquistar o suporte rompido com volume"))
        zones.append(EntryZone("segura", sma20,
                               "Se retomar a SMA20 com confirmacao"))

        met = sum(1 for c in conditions if c.met)
        return EntryStrategy(
            action="NAO_OPERAR",
            reason="Suporte rompido. Aguardar reconquista antes de comprar.",
            conditions=conditions,
            entry_zones=zones,
            invalidation=f"Se perder R$ {second_support:.2f}, cenario de baixa se intensifica" if second_support > 0 else "",
            conditions_met=met,
            conditions_total=len(conditions),
        )

    elif context == "SOBREVENDA_EXTREMA":
        conditions = [
            cond_rsi_not_oversold,
            EntryCondition(
                trigger="reversal_candle",
                label="Candle de reversao (hammer, engulfing)",
                met=False,
            ),
            EntryCondition(
                trigger="volume_buyer",
                label="Volume comprador crescente",
                met=change_1d > 0 and volume_ratio > 1,
            ),
            cond_macd_positive,
        ]

        zones = []
        if nearest_support > 0:
            zones.append(EntryZone("agressiva", nearest_support,
                                   "Se formar fundo duplo ou hammer no suporte"))
        zones.append(EntryZone("conservadora", sma20,
                               "Se RSI cruzar acima de 30 e retomar SMA20"))

        met = sum(1 for c in conditions if c.met)
        return EntryStrategy(
            action="AGUARDAR",
            reason=f"RSI em {rsi:.0f} indica sobrevenda extrema. Possivel reversao, mas precisa confirmacao.",
            conditions=conditions,
            entry_zones=zones,
            invalidation="Se RSI continuar caindo e perder proximo suporte",
            conditions_met=met,
            conditions_total=len(conditions),
        )

    elif context == "PULLBACK_SAUDAVEL":
        conditions = [
            EntryCondition(
                trigger="support_hold",
                label=f"Suporte em R$ {nearest_support:.2f} segurar" if nearest_support > 0 else "Suporte segurar",
                met=price > nearest_support if nearest_support > 0 else True,
                level=nearest_support,
            ),
            cond_rsi_healthy,
            EntryCondition(
                trigger="above_sma50",
                label=f"Manter acima da SMA50 (R$ {sma50:.2f})",
                met=price > sma50,
                level=sma50,
            ),
            cond_volume_ok,
        ]

        zones = []
        if nearest_support > 0:
            zones.append(EntryZone("agressiva", nearest_support,
                                   "No teste do suporte com candle de forca"))
        zones.append(EntryZone("conservadora", price,
                               "No preco atual com stop curto abaixo do suporte"))

        met = sum(1 for c in conditions if c.met)
        raw_action = "COMPRA_CONDICIONAL" if met >= 3 else "AGUARDAR"
        return EntryStrategy(
            action=_cap_action_by_score(raw_action, score),
            reason="Recuo saudavel em tendencia de alta. Boa oportunidade se suporte segurar.",
            conditions=conditions,
            entry_zones=zones,
            invalidation=f"Se perder R$ {sma50:.2f} (SMA50), tendencia de alta comprometida",
            conditions_met=met,
            conditions_total=len(conditions),
        )

    elif context in ("BREAKOUT", "TENDENCIA_ALTA"):
        conditions = [
            cond_above_sma20,
            cond_rsi_healthy,
            cond_macd_positive,
            cond_trend_up,
        ]

        zones = []
        if context == "BREAKOUT" and nearest_resistance > 0:
            # Entry on the pullback to the broken level
            zones.append(EntryZone("agressiva", nearest_resistance,
                                   "Pullback ao nivel de rompimento"))
        zones.append(EntryZone("conservadora", sma20,
                               "Na SMA20 com tendencia confirmada"))

        met = sum(1 for c in conditions if c.met)
        raw_action = "COMPRAR" if met >= 3 else "COMPRA_CONDICIONAL"
        return EntryStrategy(
            action=_cap_action_by_score(raw_action, score),
            reason="Tendencia de alta com indicadores alinhados." if context == "TENDENCIA_ALTA"
                   else "Rompimento de resistencia. Entrada no pullback ao nivel rompido.",
            conditions=conditions,
            entry_zones=zones,
            invalidation=f"Se perder R$ {sma20:.2f} com volume",
            conditions_met=met,
            conditions_total=len(conditions),
        )

    elif context == "RALLY":
        conditions = [
            EntryCondition(
                trigger="wait_pullback",
                label="Aguardar recuo para a SMA20",
                met=False,
            ),
            EntryCondition(
                trigger="rsi_cool",
                label=f"RSI recuar do sobrecompra (atual: {rsi:.0f})",
                met=rsi < 65,
            ),
            cond_volume_ok,
        ]

        zones = [
            EntryZone("conservadora", sma20, "Se recuar ate a SMA20"),
        ]
        if nearest_support > 0:
            zones.append(EntryZone("segura", nearest_support,
                                   "Se corrigir ate o suporte"))

        met = sum(1 for c in conditions if c.met)
        return EntryStrategy(
            action="AGUARDAR",
            reason="Preco subiu forte. Nao comprar no topo — esperar recuo.",
            conditions=conditions,
            entry_zones=zones,
            invalidation="Se cair abaixo da SMA50, rally pode ter terminado",
            conditions_met=met,
            conditions_total=len(conditions),
        )

    elif context == "RECUPERACAO":
        conditions = [
            cond_rsi_not_oversold,
            cond_macd_positive,
            EntryCondition(
                trigger="volume_confirm",
                label="Volume confirmando recuperacao",
                met=volume_ratio > 1 and change_1d > 0,
            ),
        ]

        zones = [
            EntryZone("agressiva", price, "No preco atual com stop curto"),
            EntryZone("conservadora", sma20, "Na retomada da SMA20"),
        ]

        met = sum(1 for c in conditions if c.met)
        raw_action = "COMPRA_CONDICIONAL" if met >= 2 else "AGUARDAR"
        return EntryStrategy(
            action=_cap_action_by_score(raw_action, score),
            reason="Sinais de recuperacao. Entrada possivel com stop curto.",
            conditions=conditions,
            entry_zones=zones,
            invalidation="Se perder a minima do dia anterior",
            conditions_met=met,
            conditions_total=len(conditions),
        )

    # CONSOLIDATION / default
    conditions = [
        EntryCondition(
            trigger="breakout_up",
            label=f"Romper resistencia em R$ {nearest_resistance:.2f}" if nearest_resistance > 0 else "Romper resistencia",
            met=False,
        ),
        EntryCondition(
            trigger="volume_breakout",
            label="Volume acima de 1.5x no rompimento",
            met=False,
        ),
        cond_macd_positive,
    ]

    zones = []
    if nearest_resistance > 0:
        zones.append(EntryZone("conservadora", nearest_resistance,
                               "No rompimento da resistencia com volume"))

    met = sum(1 for c in conditions if c.met)
    return EntryStrategy(
        action="AGUARDAR",
        reason="Mercado lateralizado. Aguardar rompimento com volume.",
        conditions=conditions,
        entry_zones=zones,
        invalidation=f"Se perder R$ {nearest_support:.2f}, pode iniciar tendencia de baixa" if nearest_support > 0 else "",
        conditions_met=met,
        conditions_total=len(conditions),
    )


# ============================================
# SHORT STRATEGY
# ============================================

def _generate_short_strategy(
    context: str,
    price: float,
    change_1d: float,
    rsi: float,
    macd: float,
    macd_signal: float,
    atr: float,
    sma20: float,
    sma50: float,
    volume_ratio: float,
    nearest_support: float,
    nearest_resistance: float,
    trend: str,
) -> ShortStrategy:
    """Generates a short strategy based on the context."""

    # Favorable contexts for a short
    if context in ("CRASH", "STRONG_SELL", "BREAKDOWN", "TENDENCIA_BAIXA"):
        # Calculate stop above resistance or SMA20
        stop = max(nearest_resistance, sma20) if nearest_resistance > 0 else sma20
        stop = max(stop, price + atr * 1.5)  # Minimum 1.5 ATR

        # Targets at the supports below
        target1 = nearest_support if nearest_support > 0 else price - atr * 2
        target2 = price - atr * 3

        # Risk/reward
        risk = abs(stop - price)
        reward = abs(price - target1)
        rr = reward / risk if risk > 0 else 0

        # Setup quality
        quality = "FORTE"
        if context == "CRASH" and rsi < 25:
            quality = "FRACO"  # May revert from oversold
        elif context == "TENDENCIA_BAIXA" and rsi > 45:
            quality = "MODERADO"

        conditions = [
            EntryCondition("below_sma20", f"Preco abaixo da SMA20 (R$ {sma20:.2f})",
                          price < sma20, sma20),
            EntryCondition("macd_negative", "MACD abaixo da linha de sinal",
                          macd < macd_signal),
            EntryCondition("volume_confirm", f"Volume confirmando queda ({volume_ratio:.1f}x)",
                          volume_ratio > 1.2),
        ]

        warnings = []
        squeeze_risk = "BAIXO"
        if rsi < 25:
            warnings.append("RSI em sobrevenda extrema — risco de bounce")
            squeeze_risk = "ALTO"
        elif rsi < 35:
            warnings.append("RSI proximo de sobrevenda — monitorar")
            squeeze_risk = "MEDIO"
        if volume_ratio > 3:
            warnings.append("Volume muito alto — pode ser climax de venda (possivel reversao)")
            squeeze_risk = "ALTO"

        return ShortStrategy(
            setup_quality=quality,
            reason=f"Contexto favoravel para short: {context.lower().replace('_', ' ')}.",
            entry_conditions=conditions,
            entry_zone_min=round(price - atr * 0.3, 2),
            entry_zone_max=round(price + atr * 0.3, 2),
            stop_loss=round(stop, 2),
            target1=round(target1, 2),
            target2=round(target2, 2),
            risk_reward=round(rr, 1),
            short_squeeze_risk=squeeze_risk,
            warnings=warnings,
        )

    # Unfavorable contexts for a short
    reason = "Short nao recomendado neste contexto."
    if context in ("TENDENCIA_ALTA", "BREAKOUT", "PULLBACK_SAUDAVEL"):
        reason = "Tendencia de alta — operar vendido contra a tendencia e arriscado."
    elif context == "RECUPERACAO":
        reason = "Sinais de recuperacao — short arriscado."
    elif context == "CONSOLIDACAO":
        reason = "Sem direcao definida — aguardar rompimento para definir lado."

    return ShortStrategy(
        setup_quality="INVIAVEL",
        reason=reason,
    )


# ============================================
# EXIT STRATEGY
# ============================================

def _generate_exit_strategy(
    context: str,
    price: float,
    change_1d: float,
    rsi: float,
    macd: float,
    macd_signal: float,
    atr: float,
    sma20: float,
    sma50: float,
    volume_ratio: float,
    nearest_support: float,
    nearest_resistance: float,
    trend: str,
) -> ExitStrategy:
    """Generates an exit strategy for someone who already holds a long position."""

    trailing_stop = round(price - atr * 2, 2)
    trailing_pct = round(((trailing_stop - price) / price) * 100, 1)

    # Partial exit at the nearest target
    partial_price = nearest_resistance if nearest_resistance > 0 else round(price + atr * 2, 2)
    partial_condition = "Vender 50% no alvo / resistencia"

    # Full exit
    full_price = nearest_support if nearest_support > 0 else trailing_stop
    full_condition = "Vender tudo se perder suporte ou trailing stop"

    sell_signals = []
    hold_conditions = []

    # Active sell signals
    if rsi > 70:
        sell_signals.append(f"RSI em sobrecompra ({rsi:.0f})")
    if macd < macd_signal:
        sell_signals.append("MACD cruzou para baixo")
    if price < sma20:
        sell_signals.append(f"Preco perdeu SMA20 (R$ {sma20:.2f})")
    if volume_ratio > 2 and change_1d < -2:
        sell_signals.append(f"Volume de venda alto ({volume_ratio:.1f}x) com queda")

    # Conditions to keep holding
    if price > sma20:
        hold_conditions.append(f"Preco acima da SMA20 (R$ {sma20:.2f})")
    if rsi > 40 and rsi < 70:
        hold_conditions.append(f"RSI saudavel ({rsi:.0f})")
    if macd > macd_signal:
        hold_conditions.append("MACD positivo")
    if trend == "ALTA":
        hold_conditions.append("Tendencia de alta intacta")

    # Adjustments by context
    if context in ("CRASH", "STRONG_SELL", "BREAKDOWN"):
        sell_signals.insert(0, "CONTEXTO DE QUEDA — CONSIDERAR SAIDA IMEDIATA")
        full_condition = "Considerar vender tudo — cenario de risco"
        full_price = price  # Exit at the current price

    elif context == "RALLY":
        sell_signals.append("Preco subiu forte — considerar realizar parcial")
        partial_condition = "Vender 50% para garantir lucro"

    return ExitStrategy(
        trailing_stop=trailing_stop,
        trailing_stop_pct=trailing_pct,
        partial_exit_price=round(partial_price, 2),
        partial_exit_pct=50,
        partial_exit_condition=partial_condition,
        full_exit_price=round(full_price, 2),
        full_exit_condition=full_condition,
        sell_signals=sell_signals,
        hold_conditions=hold_conditions,
    )


# ============================================
# HELPERS
# ============================================

def _nearest_below(levels: List[float], price: float) -> float:
    """Returns the nearest level below the price."""
    below = [l for l in levels if l < price and l > 0]
    return max(below) if below else 0


def _nearest_above(levels: List[float], price: float) -> float:
    """Returns the nearest level above the price."""
    above = [l for l in levels if l > price]
    return min(above) if above else 0


def _second_below(levels: List[float], price: float) -> float:
    """Returns the second level below the price."""
    below = sorted([l for l in levels if l < price and l > 0], reverse=True)
    return below[1] if len(below) >= 2 else (below[0] if below else 0)
