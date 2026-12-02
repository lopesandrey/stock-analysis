"""
Opportunity detectors.

Each function receives a context (ctx) and returns a dict if it detects
an opportunity, or None.

Simple language, focused on: "is this stock worth analyzing?"
"""

from typing import Dict, Optional


def detect_wyckoff_spring(ctx: Dict) -> Optional[Dict]:
    """
    Wyckoff Spring: price tested the bottom and came back strong.
    Classic signal of an end to a decline.
    """
    wyckoff = ctx.get("wyckoff", {})
    if not isinstance(wyckoff, dict) or not wyckoff:
        return None

    phase = wyckoff.get("phase", "")
    events = wyckoff.get("events", [])
    confidence_wy = wyckoff.get("confidence", 0)

    has_spring = any(
        isinstance(e, dict) and e.get("type", "").upper() == "SPRING"
        for e in events
    ) if events else False

    is_accumulation = phase == "ACCUMULATION"

    if has_spring and is_accumulation:
        conf = min(0.9, 0.5 + (confidence_wy / 300))
        return {
            "detected": True,
            "opportunity_type": "WYCKOFF_SPRING",
            "score": min(95, 75 + confidence_wy // 10),
            "confidence": round(conf, 2),
            "urgency": "HIGH",
            "title": "Testou fundo e voltou",
            "description": "Preco caiu abaixo do suporte e recuperou rapidamente. Sinal classico de fim de queda e possivel inicio de alta.",
            "signals": ["Teste de fundo confirmado", "Fase de acumulacao"],
            "expires_in_hours": 48,
        }
    return None


def detect_regime_transition(ctx: Dict) -> Optional[Dict]:
    """
    Uptrend forming: stock moving from sideways to trend.
    """
    adx = ctx.get("adx", 0)
    plus_di = ctx.get("plus_di", 0)
    minus_di = ctx.get("minus_di", 0)
    regime = ctx.get("regime", {})
    rsi = ctx.get("rsi", 50)

    regime_type = regime.get("type", "") if isinstance(regime, dict) else ""
    bullish = plus_di > minus_di
    di_spread = plus_di - minus_di

    # Only detect real transition (not already strong trend)
    is_trend_birth = 22 < adx < 40 and bullish and di_spread > 8 and rsi < 70

    if is_trend_birth:
        confidence = min(0.8, 0.4 + min(0.2, (adx - 20) / 30) + min(0.15, di_spread / 40))
        return {
            "detected": True,
            "opportunity_type": "REGIME_TRANSITION",
            "score": min(82, int(55 + adx * 0.5)),
            "confidence": round(confidence, 2),
            "urgency": "HIGH" if adx > 28 else "MEDIUM",
            "title": "Inicio de tendencia de alta",
            "description": f"Acao saindo de lateralizacao com forca altista dominante. Possivel inicio de alta sustentada.",
            "signals": ["Tendencia nascendo", "Forca altista dominante"],
            "expires_in_hours": 48,
        }
    return None


def detect_bullish_fvg_support(ctx: Dict) -> Optional[Dict]:
    """
    Price gap at a support zone: strong region for entry.
    """
    bullish_fvgs = ctx.get("bullish_fvgs", [])
    nearest = ctx.get("nearest_bullish_fvg")
    supports = ctx.get("supports", [])
    val = ctx.get("val")
    price = ctx.get("price", 0)

    if not price:
        return None

    fvgs_to_check = []
    if nearest and isinstance(nearest, dict):
        fvgs_to_check.append(nearest)
    for fvg in bullish_fvgs:
        if isinstance(fvg, dict) and not fvg.get("filled", True):
            fvgs_to_check.append(fvg)

    for fvg in fvgs_to_check:
        fvg_bottom = fvg.get("bottom", fvg.get("low", 0))
        fvg_top = fvg.get("top", fvg.get("high", 0))
        if not fvg_bottom or not fvg_top:
            continue
        if abs(price - fvg_bottom) / price > 0.04:
            continue

        near_support = any(abs(fvg_bottom - s) / price < 0.03 for s in supports) if supports else False
        near_val = abs(fvg_bottom - val) / price < 0.03 if val and val > 0 else False

        if near_support or near_val:
            confidence = 0.6 + (0.1 if near_support else 0) + (0.1 if near_val else 0)
            return {
                "detected": True,
                "opportunity_type": "BULLISH_FVG_SUPPORT",
                "score": 75,
                "confidence": round(min(0.85, confidence), 2),
                "urgency": "MEDIUM",
                "title": "Zona de entrada forte",
                "description": f"Regiao de suporte reforçada entre R${fvg_bottom:.2f} e R${fvg_top:.2f}. Zona interessante para analise.",
                "signals": ["Suporte reforçado", "Gap de preco proximo"],
                "expires_in_hours": 48,
            }
    return None


def detect_volume_breakout(ctx: Dict) -> Optional[Dict]:
    """
    Breakout with volume: price rising on high volume.
    """
    price = ctx.get("price", 0)
    poc = ctx.get("poc")
    volume_ratio = ctx.get("volume_ratio", 1.0)
    volume_trend = ctx.get("volume_trend", "NORMAL")
    sma20 = ctx.get("sma20", 0)
    rsi = ctx.get("rsi", 50)

    if not poc or not price or rsi > 75:
        return None

    distance_from_poc = (price - poc) / poc if poc > 0 else 0
    above_poc = 0 < distance_from_poc < 0.06
    high_volume = volume_ratio > 1.3 or volume_trend == "HIGH"
    above_sma = price > sma20 if sma20 else True

    if above_poc and high_volume and above_sma:
        confidence = 0.5 + min(0.15, (volume_ratio - 1.0) / 4) + (0.1 if above_sma else 0)
        return {
            "detected": True,
            "opportunity_type": "VOLUME_BREAKOUT",
            "score": min(80, int(58 + volume_ratio * 8)),
            "confidence": round(min(0.8, confidence), 2),
            "urgency": "HIGH" if volume_ratio > 1.8 else "MEDIUM",
            "title": "Rompimento com volume",
            "description": f"Preco rompeu nivel importante com volume {volume_ratio:.1f}x acima do normal. Movimento pode continuar.",
            "signals": ["Volume acima da media", "Rompimento de nivel"],
            "expires_in_hours": 48,
        }
    return None


def detect_institutional_accumulation(ctx: Dict) -> Optional[Dict]:
    """
    Big players accumulating: signs that institutions are accumulating.
    """
    accumulation = ctx.get("accumulation", False)
    distribution = ctx.get("distribution", False)
    obv_trend = ctx.get("obv_trend", "")
    adx = ctx.get("adx", 0)
    rsi = ctx.get("rsi", 50)
    structure_type = ctx.get("structure", {}).get("structure_type", "")

    acc_signal = accumulation and not distribution
    obv_bullish = obv_trend == "BULLISH"
    not_overbought = rsi < 65
    bullish_structure = structure_type == "BULLISH"
    consolidating = adx < 25

    signals_count = sum([acc_signal, obv_bullish, not_overbought, bullish_structure, consolidating])

    # Need accumulation + at least 3 other signals
    if acc_signal and obv_bullish and signals_count >= 4:
        confidence = min(0.85, 0.3 + signals_count * 0.11)
        return {
            "detected": True,
            "opportunity_type": "INSTITUTIONAL_ACCUMULATION",
            "score": min(85, 52 + signals_count * 6),
            "confidence": round(confidence, 2),
            "urgency": "MEDIUM",
            "title": "Acumulacao institucional",
            "description": "Fluxo de dinheiro institucional entrando enquanto preco consolida. Possivel alta em breve.",
            "signals": ["Acumulacao institucional", "Fluxo positivo"],
            "expires_in_hours": 48,
        }
    return None


def detect_bos_confluence(ctx: Dict) -> Optional[Dict]:
    """
    Confirmed uptrend structure: multiple indicators point up.
    """
    structure = ctx.get("structure", {})
    rsi = ctx.get("rsi", 50)
    confluence = ctx.get("confluence", {})

    if not isinstance(structure, dict) or not isinstance(confluence, dict):
        return None

    structure_type = structure.get("structure_type", "")
    confluence_direction = confluence.get("direction", "")
    bullish_votes = confluence.get("bullish_votes", 0)
    total_votes = confluence.get("total_votes", 0)

    is_bullish = structure_type == "BULLISH"
    confluence_bullish = confluence_direction == "BULLISH" and bullish_votes >= 4
    good_rsi = 35 < rsi < 70  # Not oversold nor overbought

    if is_bullish and confluence_bullish and good_rsi:
        confidence = min(0.8, 0.35 + bullish_votes / 15)
        return {
            "detected": True,
            "opportunity_type": "BOS_CONFLUENCE",
            "score": min(82, 50 + bullish_votes * 4),
            "confidence": round(confidence, 2),
            "urgency": "MEDIUM",
            "title": "Multiplos sinais de alta",
            "description": f"{bullish_votes} de {total_votes} indicadores apontam alta. Tendencia confirmada por multiplas fontes.",
            "signals": ["Estrutura de alta", f"{bullish_votes} sinais positivos"],
            "expires_in_hours": 48,
        }
    return None


def detect_oversold_divergence(ctx: Dict) -> Optional[Dict]:
    """
    Oversold with reversal: stock very cheap with signs of recovery.
    """
    rsi = ctx.get("rsi", 50)
    rsi_div = ctx.get("rsi_divergence", "")
    supports = ctx.get("supports", [])
    price = ctx.get("price", 0)

    is_oversold = rsi < 32
    has_div = str(rsi_div).upper() not in ("NONE", "", "BEARISH") and rsi_div is not None
    near_support = any(abs(price - s) / price < 0.04 for s in supports) if supports and price > 0 else False

    signals_met = sum([is_oversold, has_div, near_support])

    if is_oversold and signals_met >= 2:
        confidence = min(0.8, 0.35 + signals_met * 0.15)
        signals = ["Acao muito barata (RSI baixo)"]
        if has_div:
            signals.append("Sinal de reversao")
        if near_support:
            signals.append("Proximo a suporte")

        return {
            "detected": True,
            "opportunity_type": "OVERSOLD_DIVERGENCE",
            "score": min(80, 55 + signals_met * 8),
            "confidence": round(confidence, 2),
            "urgency": "HIGH",
            "title": "Acao em sobrevenda",
            "description": f"Indicadores mostram acao excessivamente vendida (RSI {rsi:.0f}). Pode estar em ponto interessante para analise.",
            "signals": signals,
            "expires_in_hours": 48,
        }
    return None


def detect_smart_money_divergence(ctx: Dict) -> Optional[Dict]:
    """
    Decline with positive institutional flow: price falling but big players accumulating.
    """
    return_5d = ctx.get("return_5d", 0)
    obv_trend = ctx.get("obv_trend", "")
    accumulation = ctx.get("accumulation", False)
    distribution = ctx.get("distribution", False)
    rsi = ctx.get("rsi", 50)

    price_dropping = return_5d < -3
    obv_bullish = obv_trend == "BULLISH"
    acc_signal = accumulation and not distribution
    in_fear_zone = rsi < 45

    signals_met = sum([price_dropping, obv_bullish, acc_signal, in_fear_zone])

    if price_dropping and (obv_bullish or acc_signal) and signals_met >= 3:
        confidence = min(0.75, 0.3 + signals_met * 0.12)
        signals = [f"Caiu {abs(return_5d):.1f}% em 5 dias"]
        if obv_bullish or acc_signal:
            signals.append("Fluxo institucional positivo")

        return {
            "detected": True,
            "opportunity_type": "SMART_MONEY_DIVERGENCE",
            "score": min(75, 50 + signals_met * 6),
            "confidence": round(confidence, 2),
            "urgency": "MEDIUM",
            "title": "Queda com fluxo institucional",
            "description": f"Preco caiu {abs(return_5d):.1f}% mas institucionais estao acumulando. Possivel oportunidade.",
            "signals": signals,
            "expires_in_hours": 48,
        }
    return None


# All detectors (only buy opportunities)
ALL_DETECTORS = [
    detect_wyckoff_spring,
    detect_regime_transition,
    detect_bullish_fvg_support,
    detect_volume_breakout,
    detect_institutional_accumulation,
    detect_bos_confluence,
    detect_oversold_divergence,
    detect_smart_money_divergence,
]
