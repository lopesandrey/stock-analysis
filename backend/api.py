#!/usr/bin/env python3
"""
📊 API for B3 Stock Analysis
Version 5.0 - Professional Modular Structure

Entry point of the Flask application.
"""

import json
import numpy as np
from datetime import datetime
from typing import Dict, List
from concurrent.futures import ThreadPoolExecutor, as_completed
from flask import Flask, jsonify, request
from flask_cors import CORS


def sanitize_for_json(obj):
    """
    Recursively converts numpy types to native Python types for JSON serialization.
    """
    if isinstance(obj, dict):
        return {k: sanitize_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [sanitize_for_json(item) for item in obj]
    elif isinstance(obj, (np.integer, np.int64, np.int32)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64, np.float32)):
        return float(obj)
    elif isinstance(obj, np.bool_):
        return bool(obj)
    elif isinstance(obj, np.ndarray):
        return sanitize_for_json(obj.tolist())
    elif obj is None or isinstance(obj, (str, int, float, bool)):
        return obj
    else:
        return str(obj)


# Core
from core.config import get_config
from core.constants import IBOV_STOCKS, STOCK_SECTORS
from core.timeframe_config import is_analysis_enabled, get_timeframe_info, get_param_adjustment

# Indicators
from indicators.momentum import calculate_rsi, calculate_stochastic, calculate_mfi
from indicators.trend import calculate_sma, calculate_ema, calculate_macd, calculate_adx
from indicators.volatility import (
    calculate_atr,
    calculate_bollinger,
    calculate_volatility,
)
from indicators.volume import calculate_obv, calculate_volume_analysis
from indicators.levels import calculate_fibonacci_levels, find_support_resistance

# Analysis
from analysis.patterns import detect_candlestick_patterns, get_pattern_score
from analysis.divergence import detect_rsi_divergence, detect_obv_divergence
from analysis.scoring import calculate_score
from analysis.signals import generate_signals

# Advanced Analysis
from analysis.market_structure import analyze_market_structure
from analysis.market_regime import analyze_market_regime
from analysis.volume_profile import analyze_volume_profile
from analysis.liquidity import analyze_liquidity
from analysis.fair_value_gap import analyze_fair_value_gaps
from analysis.advanced_scoring import calculate_advanced_score, get_final_recommendation
from analysis.composite_scoring import calculate_composite_score
from analysis.confluence import analyze_confluence
from analysis.summary import (
    generate_trade_suggestion,
    generate_user_summary,
    generate_compact_summary,
)

# Expert Techniques (Ichimoku, Wyckoff, Pivot Points)
from indicators.ichimoku import analyze_ichimoku
from indicators.pivots import analyze_pivots
from analysis.wyckoff import analyze_wyckoff

# Services
from services.data_service import (
    get_stock_data,
    get_stock_basic,
    get_top_stocks_by_volume,
    search_stocks,
)
from services.ai_service import (
    AIService,
    generate_ai_prompt,
    generate_comprehensive_ai_prompt,
    validate_ai_response,
)

# Simulator
from simulator.service import SimulatorService
from simulator.exceptions import (
    SimulatorException,
    PortfolioNotFoundError,
    TradeNotFoundError,
    InsufficientFundsError,
    InsufficientPositionError,
    ValidationError,
)

# Authentication
from auth.service import AuthService
from auth.decorators import (
    require_auth,
    optional_auth,
    get_current_user,
    get_current_user_id,
)
from auth.exceptions import (
    AuthenticationError,
    TokenNotFoundError,
    TokenExpiredError,
    TokenAlreadyUsedError,
    UserNotActiveError,
    UserNotFoundError,
)

# ⚠️ DEV ONLY - Development routes (remove in production)
from auth.dev_routes import dev_auth_bp


app = Flask(__name__)
CORS(app)

# ⚠️ DEV ONLY - Registers the development blueprint
# To remove: delete the 2 lines below and the import above
app.register_blueprint(dev_auth_bp)

config = get_config()

# Start scanner daemon (protected against Flask reloader double-fork)
import os
_is_reloader_child = os.environ.get("WERKZEUG_RUN_MAIN") == "true"
if _is_reloader_child or not app.debug:
    try:
        from scanner.scheduler import start_scanner
        start_scanner()
    except Exception as _e:
        print(f"[Scanner] Erro ao iniciar: {_e}")
    try:
        from scheduler.verify_job import start_verify_scheduler
        start_verify_scheduler()
    except Exception as _e:
        print(f"[VerifyScheduler] Erro ao iniciar: {_e}")

# Fallback: ensure scanner starts on first request (handles reloader edge cases)
_scanner_init_done = False

@app.before_request
def _ensure_scanner():
    global _scanner_init_done
    if _scanner_init_done:
        return
    _scanner_init_done = True
    try:
        from scanner.scheduler import start_scanner
        start_scanner()  # idempotent - no-op if already running
    except Exception as e:
        print(f"[Scanner] Erro ao iniciar via before_request: {e}")
    try:
        from scheduler.verify_job import start_verify_scheduler
        start_verify_scheduler()  # idempotent - no-op if already running
    except Exception as e:
        print(f"[VerifyScheduler] Erro ao iniciar via before_request: {e}")


# ============================================
# RECOMMENDATION NORMALIZATION (centralizada)
# ============================================

# Normalization map: internal values → 4 frontend values
_RECOMMENDATION_NORMALIZE = {
    "COMPRA_FORTE": "COMPRA",
    "COMPRA": "COMPRA",
    "COMPRA_OPORTUNIDADE": "COMPRA",
    "ATENÇÃO_COMPRA": "AGUARDAR",
    "AGUARDAR": "AGUARDAR",
    "AGUARDAR_LIQUIDEZ": "AGUARDAR",
    "CAUTELA": "AGUARDAR",
    "ATENÇÃO_VENDA": "EVITAR",
    "POSSIVEL_REVERSAO_BAIXA": "EVITAR",
    "POSSIVEL_REVERSAO_ALTA": "AGUARDAR",
    "VETO_ATIVO": "AGUARDAR",
    "VETO_CRITICO": "EVITAR",
    "EVITAR": "EVITAR",
    "VENDA": "VENDA",
}


def score_to_recommendation(score: int) -> str:
    """Convert numeric score to a normalized recommendation for the frontend."""
    if score >= 55:
        return "COMPRA"
    elif score >= 45:
        return "AGUARDAR"
    elif score >= 38:
        return "AGUARDAR"  # CAUTELA → AGUARDAR (normalized)
    else:
        return "EVITAR"


def score_to_stars(score: int) -> int:
    """Convert numeric score to stars."""
    if score >= 65:
        return 5
    elif score >= 55:
        return 4
    elif score >= 45:
        return 3
    elif score >= 38:
        return 2
    else:
        return 1


def normalize_recommendation(recommendation: str) -> str:
    """Normalize any internal recommendation to the 4 frontend values."""
    return _RECOMMENDATION_NORMALIZE.get(recommendation, recommendation)


def _build_historical_context(historical_patterns) -> dict | None:
    """Extract a historical_context dict from pattern_history results."""
    if not historical_patterns:
        return None
    try:
        patterns = historical_patterns.get("patterns", [])
        if not patterns:
            return None
        # Use the regime pattern if available, otherwise the first pattern with win_rate
        best = None
        for p in patterns:
            if p.get("type") == "REGIME" and p.get("win_rate") is not None:
                best = p
                break
        if best is None:
            for p in patterns:
                if p.get("win_rate") is not None and p.get("sample_size", 0) >= 3:
                    best = p
                    break
        if best is None:
            return None
        return {
            "win_rate": best.get("win_rate"),
            "sample_size": best.get("sample_size", 0),
            "avg_return": best.get("avg_return"),
        }
    except Exception:
        return None


# Recommendation groups for AI vs System comparison
_REC_GROUPS = {
    "COMPRA": "positive",
    "VENDA": "negative",
    "EVITAR": "negative",
    "AGUARDAR": "neutral",
}


def _check_ai_agreement(ai_rec: str, sys_rec: str) -> bool:
    """Check whether AI and the system are in the same recommendation group."""
    return _REC_GROUPS.get(ai_rec, "neutral") == _REC_GROUPS.get(sys_rec, "neutral")


def calculate_all_indicators(data: Dict, interval: str = "1d") -> Dict:
    """
    Calculate all technical indicators for a stock.

    Args:
        data: Historical data of the stock
        interval: Analysis timeframe (15m, 1h, 1d)

    Returns:
        Dict with all calculated indicators
    """
    history = data.get("history", [])

    if len(history) < 50:
        return {"valid": False, "error": "Dados insuficientes"}

    # Extract arrays
    opens = np.array([h.get("open", h.get("close", 0)) for h in history])
    closes = np.array([h.get("close", 0) for h in history])
    highs = np.array([h.get("high", h.get("close", 0)) for h in history])
    lows = np.array([h.get("low", h.get("close", 0)) for h in history])
    volumes = np.array([h.get("volume", 0) for h in history])

    current_price = closes[-1]

    # Moving Averages
    sma9 = calculate_sma(closes, 9)
    sma20 = calculate_sma(closes, 20)
    sma50 = calculate_sma(closes, 50)
    sma_long_period = get_param_adjustment(interval, "sma_long_period", 200)
    sma200 = calculate_sma(closes, sma_long_period) if len(closes) >= sma_long_period else sma50
    ema9 = calculate_ema(closes, 9)
    ema20 = calculate_ema(closes, 20)

    # Momentum
    rsi = calculate_rsi(closes, 14)
    stoch_k, stoch_d = calculate_stochastic(closes, highs, lows, 14, 3)
    mfi = calculate_mfi(highs, lows, closes, volumes, 14)

    # Trend
    macd_line, macd_signal, macd_histogram = calculate_macd(closes)
    adx, plus_di, minus_di = calculate_adx(highs, lows, closes, 14)

    # Volume
    obv, obv_trend, obv_divergence = calculate_obv(closes, volumes)
    volume_analysis = calculate_volume_analysis(volumes, closes)

    # Volatility
    atr = calculate_atr(highs, lows, closes, 14)
    bb_upper, bb_middle, bb_lower, bb_width = calculate_bollinger(closes, 20, 2.0)
    volatility = calculate_volatility(closes, 20)

    # Levels
    fibonacci = calculate_fibonacci_levels(highs, lows, 50)
    support_resistance = find_support_resistance(closes, highs, lows, 5, 3)

    # Divergences (lookback scaled by timeframe)
    div_lookback = {"15m": (40, 26), "1h": (20, 15), "1d": (15, 10)}
    rsi_lb, obv_lb = div_lookback.get(interval, (15, 10))
    rsi_div, _ = detect_rsi_divergence(closes, 14, rsi_lb)
    obv_div = detect_obv_divergence(closes, volumes, obv_lb)

    # Candlestick Patterns
    patterns = detect_candlestick_patterns(opens, highs, lows, closes)

    # Percentage distances
    dist_sma20 = ((current_price - sma20) / sma20) * 100 if sma20 > 0 else 0
    dist_sma50 = ((current_price - sma50) / sma50) * 100 if sma50 > 0 else 0
    dist_sma200 = ((current_price - sma200) / sma200) * 100 if sma200 > 0 else 0

    # Returns (candles equivalent to 5d and 20d per timeframe)
    # 15m: 1 day ≈ 26 candles (6.5h * 4), 1h: 1 day ≈ 7 candles
    candles_per_day = {"15m": 26, "1h": 7, "1d": 1}
    cpd = candles_per_day.get(interval, 1)
    ret_5d_candles = 5 * cpd
    ret_20d_candles = 20 * cpd
    return_5d = (
        ((closes[-1] - closes[-ret_5d_candles]) / closes[-ret_5d_candles]) * 100
        if len(closes) >= ret_5d_candles
        else 0
    )
    return_20d = (
        ((closes[-1] - closes[-ret_20d_candles]) / closes[-ret_20d_candles]) * 100
        if len(closes) >= ret_20d_candles
        else 0
    )

    # Bollinger position
    bb_position = (
        (current_price - bb_lower) / (bb_upper - bb_lower) * 100
        if bb_upper != bb_lower
        else 50
    )

    indicators = {
        "valid": True,
        "currentPrice": round(current_price, 2),
        # Averages
        "sma9": round(sma9, 2),
        "sma20": round(sma20, 2),
        "sma50": round(sma50, 2),
        "sma200": round(sma200, 2),
        "ema9": round(ema9, 2),
        "ema20": round(ema20, 2),
        "distSma20": round(dist_sma20, 2),
        "distSma50": round(dist_sma50, 2),
        "distSma200": round(dist_sma200, 2),
        # Momentum
        "rsi": round(rsi, 1),
        "stochK": round(stoch_k, 1),
        "stochD": round(stoch_d, 1),
        "mfi": round(mfi, 1),
        # Trend
        "macd": round(macd_line, 3),
        "macdSignal": round(macd_signal, 3),
        "macdHistogram": round(macd_histogram, 3),
        "adx": round(adx, 1),
        "plusDI": round(plus_di, 1),
        "minusDI": round(minus_di, 1),
        # Volume
        "obv": int(obv) if isinstance(obv, (np.integer, np.floating)) else obv,
        "obvTrend": obv_trend,
        "obvDivergence": (
            bool(obv_divergence)
            if isinstance(obv_divergence, (np.bool_, bool))
            else str(obv_divergence)
        ),
        "volumeRatio": volume_analysis["volume_ratio"],
        "volumeTrend": volume_analysis["volume_trend"],
        "accumulation": volume_analysis["accumulation"],
        "distribution": volume_analysis["distribution"],
        # Volatility
        "atr": round(atr, 2),
        "bbUpper": round(bb_upper, 2),
        "bbMiddle": round(bb_middle, 2),
        "bbLower": round(bb_lower, 2),
        "bbWidth": round(bb_width, 2),
        "bbPosition": round(bb_position, 1),
        "volatility": round(volatility, 2),
        # Levels
        "fibonacci": fibonacci,
        "supports": support_resistance["supports"],
        "resistances": support_resistance["resistances"],
        "nearestSupport": support_resistance["nearest_support"],
        "nearestResistance": support_resistance["nearest_resistance"],
        # Divergences
        "rsiDivergence": rsi_div,
        "obvDivergenceType": obv_div,
        # Patterns
        "candlestickPatterns": patterns,
        # Returns
        "return5d": round(return_5d, 2),
        "return20d": round(return_20d, 2),
    }

    return indicators


def analyze_stock(
    symbol: str,
    data: Dict,
    include_advanced: bool = True,
    interval: str = "1d",
    user_id: int = None,
    scanner_opportunity_id: int = None,
) -> Dict:
    """
    Run full analysis of a stock.

    Args:
        symbol: Stock ticker
        data: Historical data
        include_advanced: Whether to include advanced analyses (default: True)
        interval: Analysis timeframe (15m, 1h, 1d) - default: 1d
        user_id: User ID (for feature flags)

    Returns:
        Dict with complete analysis
    """
    from core.features import get_user_features, Feature

    features = get_user_features(user_id)
    # Calculate indicators
    indicators = calculate_all_indicators(data, interval=interval)

    if not indicators.get("valid"):
        return {"valid": False}

    # Extract basic data
    patterns = indicators.get("candlestickPatterns", [])
    plus_di = indicators.get("plusDI", 25)
    minus_di = indicators.get("minusDI", 25)
    sma20 = indicators.get("sma20", 0)
    sma50 = indicators.get("sma50", 0)
    current_price = indicators.get("currentPrice", 0)

    # ============================================
    # ADVANCED ANALYSES (calculated BEFORE the base score)
    # ============================================
    advanced_analysis = {}
    advanced_score_result = None
    trade_suggestion = None

    # Variables for advanced analyses (used in the base score)
    structure_analysis = None
    regime_analysis = None
    liquidity_analysis = None
    volume_profile_analysis = None

    if include_advanced:
        try:
            # Extract arrays for advanced analyses
            history = data.get("history", [])
            opens = np.array([h.get("open", h.get("close", 0)) for h in history])
            closes = np.array([h.get("close", 0) for h in history])
            highs = np.array([h.get("high", h.get("close", 0)) for h in history])
            lows = np.array([h.get("low", h.get("close", 0)) for h in history])
            volumes = np.array([h.get("volume", 0) for h in history])

            # 1. Market Structure
            structure_analysis = analyze_market_structure(
                highs, lows, closes, lookback=5
            )
            advanced_analysis["market_structure"] = structure_analysis

            # 2. Market Regime
            regime_analysis = analyze_market_regime(
                adx=indicators.get("adx", 20),
                plus_di=indicators.get("plusDI", 25),
                minus_di=indicators.get("minusDI", 25),
                atr=indicators.get("atr", 0),
                current_price=current_price,
                volatility=indicators.get("volatility", 2),
                bb_width=indicators.get("bbWidth", 0.05),
                closes=closes,
                highs=highs,
                lows=lows,
                structure_type=structure_analysis.get("structure_type", "RANGING"),
            )
            advanced_analysis["market_regime"] = regime_analysis

            # 3. Volume Profile
            volume_profile_analysis = analyze_volume_profile(
                closes, highs, lows, volumes, lookback=50
            )
            advanced_analysis["volume_profile"] = volume_profile_analysis

            # 4. Liquidity Zones
            liquidity_analysis = analyze_liquidity(
                opens, highs, lows, closes, volumes, lookback=50
            )
            advanced_analysis["liquidity"] = liquidity_analysis

            # 5. Fair Value Gaps
            fvg_analysis = analyze_fair_value_gaps(
                opens, highs, lows, closes, lookback=50, min_gap_pct=0.3
            )
            advanced_analysis["fvg"] = fvg_analysis

        except Exception as e:
            print(f"Erro nas análises avançadas básicas de {symbol}: {e}")
            import traceback

            traceback.print_exc()
            # Continue even if there is an error in the advanced analyses

    # ============================================
    # CALCULATE BASE SCORE (5 technical categories)
    # ============================================
    # Pass regime for adaptive weights (if available)
    detected_regime = regime_analysis.get("type") if regime_analysis else None
    score_result = calculate_score(
        indicators=indicators,
        patterns=patterns,
        regime_type=detected_regime,
    )

    # Generate signals
    signals = generate_signals(indicators, score_result, patterns)

    # Calculate signal confluence (CSS)
    confluence_data = analyze_confluence(
        indicators=indicators,
        structure_analysis=structure_analysis,
        regime_analysis=regime_analysis,
    )

    # Determine trend
    if plus_di > minus_di and current_price > sma20:
        trend = "ALTA"
    elif minus_di > plus_di and current_price < sma20:
        trend = "BAIXA"
    else:
        trend = "LATERAL"

    # ============================================
    # CONTINUE ADVANCED ANALYSES (specialized techniques + advanced score)
    # ============================================
    if include_advanced and not advanced_analysis.get("error"):
        try:
            # Extract arrays again (may not be defined if an error occurred earlier)
            history = data.get("history", [])
            opens = np.array([h.get("open", h.get("close", 0)) for h in history])
            closes = np.array([h.get("close", 0) for h in history])
            highs = np.array([h.get("high", h.get("close", 0)) for h in history])
            lows = np.array([h.get("low", h.get("close", 0)) for h in history])
            volumes = np.array([h.get("volume", 0) for h in history])

            # 6. Ichimoku Kinko Hyo (Goichi Hosoda)
            # Check if enabled for this timeframe (designed for daily charts)
            if is_analysis_enabled(interval, "ichimoku"):
                try:
                    ichimoku_analysis = analyze_ichimoku(highs, lows, closes)
                    advanced_analysis["ichimoku"] = ichimoku_analysis
                except Exception as ichimoku_err:
                    print(f"Ichimoku analysis error for {symbol}: {ichimoku_err}")
                    advanced_analysis["ichimoku"] = {"error": str(ichimoku_err)}
            else:
                advanced_analysis["ichimoku"] = {
                    "disabled": True,
                    "reason": f"Ichimoku desabilitado para timeframe {interval} - projetado para gráfico diário",
                }

            # 7. Wyckoff Analysis (Richard Wyckoff)
            # Check if enabled for this timeframe (requires daily data for accumulation/distribution)
            if is_analysis_enabled(interval, "wyckoff"):
                try:
                    # v2.0: Pass Volume Profile for range validation
                    wyckoff_volume_profile = None
                    if volume_profile_analysis:
                        wyckoff_volume_profile = {
                            "poc": volume_profile_analysis.get("poc", 0),
                            "vah": volume_profile_analysis.get("vah", 0),
                            "val": volume_profile_analysis.get("val", 0),
                        }

                    wyckoff_analysis = analyze_wyckoff(
                        highs,
                        lows,
                        closes,
                        volumes,
                        lookback=50,
                        volume_profile=wyckoff_volume_profile,
                    )
                    advanced_analysis["wyckoff"] = wyckoff_analysis
                except Exception as wyckoff_err:
                    print(f"Wyckoff analysis error for {symbol}: {wyckoff_err}")
                    import traceback

                    traceback.print_exc()
                    advanced_analysis["wyckoff"] = {"error": str(wyckoff_err)}
            else:
                advanced_analysis["wyckoff"] = {
                    "disabled": True,
                    "reason": f"Wyckoff desabilitado para timeframe {interval} - requer gráfico diário",
                }

            # 8. Pivot Points (Multi-method)
            try:
                pivot_analysis = analyze_pivots(
                    highs, lows, closes, opens, current_price
                )
                advanced_analysis["pivots"] = pivot_analysis
            except Exception as pivot_err:
                print(f"Pivot Points analysis error for {symbol}: {pivot_err}")
                advanced_analysis["pivots"] = {"error": str(pivot_err)}

            # 9. Advanced Score (modifiers including expert techniques)
            # IMPROVED: Pass indicators to the veto system
            advanced_score_result = calculate_advanced_score(
                base_score=score_result.final_score,
                structure_analysis=structure_analysis,
                regime_analysis=regime_analysis,
                volume_profile_analysis=volume_profile_analysis,
                liquidity_analysis=liquidity_analysis,
                fvg_analysis=fvg_analysis,
                indicators=indicators,  # NEW: for veto checks (RSI, distSma20)
            )

            # 7. Final Recommendation
            final_rec = get_final_recommendation(
                advanced_score_result, score_result.recommendation
            )

            # 8. Trade Suggestion
            trade_suggestion = generate_trade_suggestion(
                current_price=current_price,
                structure_analysis=structure_analysis,
                regime_analysis=regime_analysis,
                volume_profile=volume_profile_analysis,
                liquidity_analysis=liquidity_analysis,
                fvg_analysis=fvg_analysis,
                advanced_score=advanced_score_result.final_score,
                atr=indicators.get("atr", 0),
            )

            # 9. User Summary
            user_summary = generate_user_summary(
                symbol=symbol,
                current_price=current_price,
                advanced_score=advanced_score_result.final_score,
                recommendation=final_rec,
                trade_suggestion=trade_suggestion,
                structure_analysis=structure_analysis,
                regime_analysis=regime_analysis,
                confluence_factors=advanced_score_result.confluence_factors,
                risk_factors=advanced_score_result.risk_factors,
            )

            compact_summary = generate_compact_summary(
                symbol=symbol,
                advanced_score=advanced_score_result.final_score,
                recommendation=final_rec,
                trade_suggestion=trade_suggestion,
            )

            # IMPROVED: Includes veto information in the response
            veto_info = {}
            if advanced_score_result.veto_result:
                vr = advanced_score_result.veto_result
                veto_info = {
                    "veto_active": vr.has_veto,
                    "veto_critical": vr.has_critical_veto,
                    "vetos": vr.vetos,
                    "critical_vetos": vr.critical_vetos,
                    "forced_recommendation": vr.forced_recommendation,
                    "max_stars": vr.max_stars,
                }

            advanced_analysis["advanced_score"] = {
                "base_score": advanced_score_result.base_score,
                "modifier": advanced_score_result.advanced_modifier,
                "final_score": advanced_score_result.final_score,
                "modifiers_breakdown": advanced_score_result.modifiers_breakdown,
                "confluence_factors": advanced_score_result.confluence_factors,
                "risk_factors": advanced_score_result.risk_factors,
                "veto_info": veto_info,  # NEW: veto information
            }

            advanced_analysis["final_recommendation"] = final_rec
            advanced_analysis["trade_suggestion"] = {
                "action": trade_suggestion.action,
                "entry_zone": trade_suggestion.entry_zone,
                "targets": trade_suggestion.targets,
                "stop_loss": trade_suggestion.stop_loss,
                "risk_reward": trade_suggestion.risk_reward,
                "position_size": trade_suggestion.position_size,
                "confidence": trade_suggestion.confidence,
            }
            advanced_analysis["user_summary"] = user_summary
            advanced_analysis["compact_summary"] = compact_summary

            # 10. Timeframe info - information about disabled analyses
            advanced_analysis["timeframe_info"] = get_timeframe_info(interval)

        except Exception as e:
            print(f"Erro na análise avançada de {symbol}: {e}")
            import traceback

            traceback.print_exc()
            advanced_analysis["error"] = str(e)

    # ============================================
    # RESOLVE FINAL RECOMMENDATION
    # ============================================
    # Derive recommendation from the base score using the centralized function
    final_score = score_result.final_score
    final_recommendation = score_to_recommendation(final_score)
    final_stars = score_to_stars(final_score)
    final_confidence = score_result.confidence

    # If an active veto exists, use values from the advanced recommendation
    # BUT keep the base score (we don't want a 1/100 score just because of modifiers)
    if include_advanced and advanced_analysis.get("final_recommendation"):
        final_rec = advanced_analysis.get("final_recommendation", {})
        if final_rec.get("veto_active"):
            final_recommendation = normalize_recommendation(
                final_rec.get("recommendation", final_recommendation)
            )
            final_stars = min(final_rec.get("stars", final_stars), final_stars)
            conf = final_rec.get("confidence", final_confidence)
            if isinstance(conf, str):
                conf_map = {"BAIXA": 30, "MÉDIA": 50, "MEDIA": 50, "ALTA": 70}
                final_confidence = conf_map.get(conf.upper(), 50)
            else:
                final_confidence = conf

    # ============================================
    # COMPOSITE SCORE (TECHNICAL + FUNDAMENTAL + CONFLUENCE + MACRO)
    # ============================================
    fundamental_scoring_data = None
    composite_result = None
    macro_context = None

    # Apply confluence bonus to the technical score
    confluence_bonus = (
        confluence_data.get("confluence_score", 0) if confluence_data else 0
    )
    final_score = max(0, min(100, final_score + confluence_bonus))

    # Fetch macro context (IBOV, USD/BRL) - PRO+
    if features.has(Feature.MACRO_CONTEXT):
        try:
            from services.macro_service import get_macro_data, get_sector_macro_impact

            macro_data = get_macro_data()
            if macro_data:
                sector = STOCK_SECTORS.get(symbol, "Outros")
                sector_impact = get_sector_macro_impact(sector, macro_data)

                macro_modifier = sector_impact.get("macro_impact_score", 0)
                final_score = max(0, min(100, final_score + macro_modifier))

                macro_context = {
                    "ibov": {
                        "price": macro_data.ibov_price,
                        "change1d": macro_data.ibov_change_1d,
                        "change5d": macro_data.ibov_change_5d,
                        "change20d": macro_data.ibov_change_20d,
                        "regime": macro_data.ibov_regime,
                        "rsi": macro_data.ibov_rsi,
                    },
                    "usdBrl": {
                        "price": macro_data.usd_brl,
                        "change5d": macro_data.usd_change_5d,
                        "regime": macro_data.usd_regime,
                    },
                    "sectorImpact": sector_impact,
                    "macroModifier": macro_modifier,
                }
        except Exception as e:
            print(f"Erro ao buscar contexto macro para {symbol}: {e}")

    try:
        from services.fundamental_service import get_fundamental_data
        from analysis.fundamental_scoring import calculate_fundamental_score

        fund_data = get_fundamental_data(symbol)
        if fund_data:
            fundamental_scoring_data = calculate_fundamental_score(fund_data)

            # Calculate composite score (technical + fundamental)
            composite_result = calculate_composite_score(
                technical_score=final_score,
                fundamental_data=fundamental_scoring_data,
                interval=interval,
            )

            # Update final score with the composite (if no active veto)
            has_active_veto = include_advanced and advanced_analysis.get(
                "final_recommendation", {}
            ).get("veto_active")
            if not has_active_veto:
                final_score = composite_result.composite_score
                # Use centralized function to derive recommendation from score
                final_recommendation = score_to_recommendation(final_score)
                final_stars = score_to_stars(final_score)
    except Exception as e:
        print(f"Erro ao integrar fundamentalista para {symbol}: {e}")

    # ============================================
    # INSTITUTIONAL FLOW - PRO+
    # ============================================
    institutional_flow = None
    if features.has(Feature.ADVANCED_SCORING):
        try:
            from analysis.institutional_flow import analyze_institutional_flow

            history = data.get("history", [])
            if len(history) >= 20:
                flow_closes = [h.get("close", 0) for h in history]
                flow_highs = [h.get("high", h.get("close", 0)) for h in history]
                flow_lows = [h.get("low", h.get("close", 0)) for h in history]
                flow_volumes = [h.get("volume", 0) for h in history]
                institutional_flow = analyze_institutional_flow(
                    flow_closes, flow_highs, flow_lows, flow_volumes
                )
        except Exception as e:
            print(f"Erro ao analisar fluxo institucional para {symbol}: {e}")

    # ============================================
    # PATTERN RECOGNITION (HISTORICAL) - PRO+
    # ============================================
    historical_patterns = None
    if features.has(Feature.PATTERN_HISTORY):
        try:
            from analysis.pattern_history import detect_historical_patterns

            historical_patterns = detect_historical_patterns(
                ticker=symbol,
                current_score=final_score,
                current_regime=regime_analysis.get("type") if regime_analysis else None,
                current_structure=(
                    structure_analysis.get("structure_type")
                    if structure_analysis
                    else None
                ),
                current_confluence=(
                    confluence_data.get("confluence_ratio", 0) if confluence_data else 0
                ),
            )
            # Apply pattern confidence adjustment to the score
            pattern_adj = historical_patterns.get("confidence_adjustment", 0)
            if pattern_adj != 0:
                final_score = max(0, min(100, final_score + pattern_adj))
        except Exception as e:
            print(f"Erro ao detectar padrões históricos para {symbol}: {e}")

    # Enrich trade_suggestion and user_summary with historical context (if available)
    _hist_ctx = _build_historical_context(historical_patterns)
    if _hist_ctx and advanced_analysis:
        ts = advanced_analysis.get("trade_suggestion")
        if ts and isinstance(ts, dict):
            hist_wr = _hist_ctx.get("win_rate")
            if hist_wr is not None and hist_wr < 40:
                cur_size = ts.get("position_size", "FULL")
                if cur_size == "FULL":
                    ts["position_size"] = "REDUCED"
                elif cur_size == "REDUCED":
                    ts["position_size"] = "MINIMAL"
            ts["historical_win_rate"] = hist_wr

    # ============================================
    # FINAL DERIVATION: score → recommendation (after ALL modifiers)
    # ============================================
    has_active_veto = include_advanced and advanced_analysis.get(
        "final_recommendation", {}
    ).get("veto_active")
    if not has_active_veto:
        final_recommendation = score_to_recommendation(final_score)
        final_stars = score_to_stars(final_score)
    final_recommendation = normalize_recommendation(final_recommendation)

    # ============================================
    # RECORD RECOMMENDATION FOR BACKTESTING
    # ============================================
    try:
        from analysis.backtesting import record_recommendation

        record_recommendation(
            ticker=symbol,
            price=indicators.get("currentPrice", 0),
            score=final_score,
            recommendation=final_recommendation,
            stars=final_stars,
            interval=interval,
            regime=regime_analysis.get("type") if regime_analysis else None,
            structure=(
                structure_analysis.get("structure_type") if structure_analysis else None
            ),
            confluence_ratio=(
                confluence_data.get("confluence_ratio", 0) if confluence_data else 0
            ),
            has_fundamental=(
                composite_result.has_fundamental if composite_result else False
            ),
            fundamental_score=(
                composite_result.fundamental_score if composite_result else None
            ),
            scanner_opportunity_id=scanner_opportunity_id,
        )
    except Exception as e:
        print(f"Erro ao registrar recomendação para backtesting: {e}")

    # Build result
    result = {
        "valid": True,
        "ticker": symbol,
        "name": data.get("name", symbol),
        "sector": STOCK_SECTORS.get(symbol, "Outros"),
        # Score and recommendation (uses final values with veto applied)
        "score": final_score,
        "stars": final_stars,
        "recommendation": final_recommendation,
        "confidence": final_confidence,
        "riskLevel": score_result.risk_level,
        "overallRisk": score_result.risk_level,  # Alias for compatibility
        "trend": trend,
        "riskFactors": score_result.risk_factors,
        # Category scores
        "categoryScores": score_result.category_scores,
        # Targets and stops
        "price": indicators["currentPrice"],
        "stopLoss": signals.stop_loss,
        "target1": signals.target1,
        "target2": signals.target2,
        "riskReward": signals.risk_reward,
        "timeEstimate": signals.time_estimate,
        # Calculated percentages
        "target1Percent": (
            round(
                (
                    (signals.target1 - indicators["currentPrice"])
                    / indicators["currentPrice"]
                )
                * 100,
                1,
            )
            if indicators["currentPrice"] > 0
            else 0
        ),
        "target2Percent": (
            round(
                (
                    (signals.target2 - indicators["currentPrice"])
                    / indicators["currentPrice"]
                )
                * 100,
                1,
            )
            if indicators["currentPrice"] > 0
            else 0
        ),
        "stopPercent": (
            round(
                (
                    (signals.stop_loss - indicators["currentPrice"])
                    / indicators["currentPrice"]
                )
                * 100,
                1,
            )
            if indicators["currentPrice"] > 0
            else 0
        ),
        # Main indicators
        "rsi": indicators["rsi"],
        "mfi": indicators["mfi"],
        "stochK": indicators["stochK"],
        "stochD": indicators["stochD"],
        "adx": indicators["adx"],
        "plusDI": indicators["plusDI"],
        "minusDI": indicators["minusDI"],
        "macd": indicators["macd"],
        "macdSignal": indicators["macdSignal"],
        "macdHistogram": indicators["macdHistogram"],
        # Averages
        "sma20": indicators["sma20"],
        "sma50": indicators["sma50"],
        "sma200": indicators["sma200"],
        "ema9": indicators["ema9"],
        "distSma20": indicators["distSma20"],
        "distSma200": indicators["distSma200"],
        # Volume
        "volumeRatio": indicators["volumeRatio"],
        "obvTrend": indicators["obvTrend"],
        # Volatility
        "atr": indicators["atr"],
        "volatility": indicators["volatility"],
        "bbPosition": indicators["bbPosition"],
        # Levels
        "fibonacci": indicators["fibonacci"],
        "supports": indicators["supports"],
        "resistances": indicators["resistances"],
        # Divergences
        "rsiDivergence": indicators["rsiDivergence"],
        # Patterns
        "patterns": indicators["candlestickPatterns"],
        # Returns
        "return5d": indicators["return5d"],
        "return20d": indicators["return20d"],
        # Signals
        "bullishSignals": signals.bullish_signals,
        "bearishSignals": signals.bearish_signals,
        "neutralSignals": signals.neutral_signals,
        # All indicators (for AI)
        "indicators": indicators,
        # COMPOSITE SCORE (technical + fundamental)
        "compositeScore": (
            {
                "technicalScore": (
                    composite_result.technical_score
                    if composite_result
                    else final_score
                ),
                "fundamentalScore": (
                    composite_result.fundamental_score if composite_result else None
                ),
                "compositeScore": (
                    composite_result.composite_score
                    if composite_result
                    else final_score
                ),
                "technicalWeight": (
                    composite_result.technical_weight if composite_result else 1.0
                ),
                "fundamentalWeight": (
                    composite_result.fundamental_weight if composite_result else 0.0
                ),
                "flagModifier": (
                    composite_result.flag_modifier if composite_result else 0
                ),
                "flagsApplied": (
                    composite_result.flags_applied if composite_result else []
                ),
                "hasFundamental": (
                    composite_result.has_fundamental if composite_result else False
                ),
            }
            if composite_result
            else None
        ),
        # Fundamental data (scores and flags)
        "fundamentalData": (
            fundamental_scoring_data if fundamental_scoring_data else None
        ),
        # Signal confluence (CSS)
        "confluence": confluence_data,
        # ADVANCED ANALYSES
        "advancedAnalysis": advanced_analysis if advanced_analysis else None,
        # MACRO CONTEXT (IBOV, USD, sector)
        "macroContext": macro_context,
        # HISTORICAL PATTERNS
        "historicalPatterns": historical_patterns,
        # INSTITUTIONAL FLOW
        "institutionalFlow": institutional_flow,
    }

    # ============================================
    # SMART TRADE PLAN (Market Context + Entry/Exit/Short)
    # ============================================
    try:
        from analysis.market_context import detect_market_context
        from analysis.entry_strategy import generate_smart_trade_plan

        history = data.get("history", [])
        closes_arr = np.array([h.get("close", 0) for h in history])
        highs_arr = np.array([h.get("high", h.get("close", 0)) for h in history])
        lows_arr = np.array([h.get("low", h.get("close", 0)) for h in history])
        volumes_arr = np.array([h.get("volume", 0) for h in history])

        # 1. Detect market context
        market_ctx = detect_market_context(
            current_price=current_price,
            closes=closes_arr,
            highs=highs_arr,
            lows=lows_arr,
            volumes=volumes_arr,
            rsi=indicators.get("rsi", 50),
            macd=indicators.get("macd", 0),
            macd_signal=indicators.get("macdSignal", 0),
            macd_histogram=indicators.get("macdHistogram", 0),
            adx=indicators.get("adx", 20),
            atr=indicators.get("atr", 0),
            sma20=indicators.get("sma20", 0),
            sma50=indicators.get("sma50", 0),
            sma200=indicators.get("sma200", 0),
            volume_ratio=indicators.get("volumeRatio", 1),
            bb_position=indicators.get("bbPosition", 50),
            supports=indicators.get("supports", []),
            resistances=indicators.get("resistances", []),
            trend=trend,
            interval=interval,
        )

        # 2. Generate complete trade plan
        smart_plan = generate_smart_trade_plan(
            context_type=market_ctx.context_type,
            context_label=market_ctx.label,
            context_description=market_ctx.description,
            context_severity=market_ctx.severity,
            current_price=current_price,
            closes=closes_arr,
            rsi=indicators.get("rsi", 50),
            macd=indicators.get("macd", 0),
            macd_signal=indicators.get("macdSignal", 0),
            macd_histogram=indicators.get("macdHistogram", 0),
            adx=indicators.get("adx", 20),
            atr=indicators.get("atr", 0),
            sma20=indicators.get("sma20", 0),
            sma50=indicators.get("sma50", 0),
            sma200=indicators.get("sma200", 0),
            volume_ratio=indicators.get("volumeRatio", 1),
            bb_position=indicators.get("bbPosition", 50),
            supports=indicators.get("supports", []),
            resistances=indicators.get("resistances", []),
            trend=trend,
            score=final_score,
        )

        # 3. Serialize to JSON
        result["smartTradePlan"] = {
            "context": {
                "type": smart_plan.context_type,
                "label": smart_plan.context_label,
                "description": smart_plan.context_description,
                "severity": smart_plan.context_severity,
            },
            "longStrategy": {
                "action": smart_plan.long_strategy.action,
                "reason": smart_plan.long_strategy.reason,
                "conditions": [
                    {
                        "trigger": c.trigger,
                        "label": c.label,
                        "met": c.met,
                        "level": c.level,
                    }
                    for c in smart_plan.long_strategy.conditions
                ],
                "entryZones": [
                    {"type": z.zone_type, "price": z.price, "condition": z.condition}
                    for z in smart_plan.long_strategy.entry_zones
                ],
                "invalidation": smart_plan.long_strategy.invalidation,
                "conditionsMet": smart_plan.long_strategy.conditions_met,
                "conditionsTotal": smart_plan.long_strategy.conditions_total,
            },
            "shortStrategy": {
                "setupQuality": smart_plan.short_strategy.setup_quality,
                "reason": smart_plan.short_strategy.reason,
                "entryConditions": [
                    {
                        "trigger": c.trigger,
                        "label": c.label,
                        "met": c.met,
                        "level": c.level,
                    }
                    for c in smart_plan.short_strategy.entry_conditions
                ],
                "entryZone": {
                    "min": smart_plan.short_strategy.entry_zone_min,
                    "max": smart_plan.short_strategy.entry_zone_max,
                },
                "stopLoss": smart_plan.short_strategy.stop_loss,
                "target1": smart_plan.short_strategy.target1,
                "target2": smart_plan.short_strategy.target2,
                "riskReward": smart_plan.short_strategy.risk_reward,
                "shortSqueezeRisk": smart_plan.short_strategy.short_squeeze_risk,
                "warnings": smart_plan.short_strategy.warnings,
            },
            "exitStrategy": {
                "trailingStop": smart_plan.exit_strategy.trailing_stop,
                "trailingStopPct": smart_plan.exit_strategy.trailing_stop_pct,
                "partialExit": {
                    "price": smart_plan.exit_strategy.partial_exit_price,
                    "percent": smart_plan.exit_strategy.partial_exit_pct,
                    "condition": smart_plan.exit_strategy.partial_exit_condition,
                },
                "fullExit": {
                    "price": smart_plan.exit_strategy.full_exit_price,
                    "condition": smart_plan.exit_strategy.full_exit_condition,
                },
                "sellSignals": smart_plan.exit_strategy.sell_signals,
                "holdConditions": smart_plan.exit_strategy.hold_conditions,
            },
        }
    except Exception as e:
        print(f"Erro ao gerar Smart Trade Plan para {symbol}: {e}")
        import traceback

        traceback.print_exc()

    # ============================================
    # VERDICT — Assertive and descriptive conclusion
    # ============================================
    try:
        from analysis.verdict import generate_verdict

        # Extract veto data from advanced_analysis
        _veto_info = (
            advanced_analysis.get("advanced_score", {}).get("veto_info", {})
            if advanced_analysis
            else {}
        )
        _veto_active = _veto_info.get("veto_active", False)
        _veto_critical = _veto_info.get("veto_critical", False)
        _veto_reasons = _veto_info.get("vetos", []) + _veto_info.get(
            "critical_vetos", []
        )

        verdict = generate_verdict(
            score=final_score,
            recommendation=final_recommendation,
            stars=final_stars,
            trend=trend,
            adx=indicators.get("adx", 20),
            signals_bullish=signals.bullish_signals,
            signals_bearish=signals.bearish_signals,
            risk_factors=score_result.risk_factors,
            category_scores=score_result.category_scores,
            confluence_data=confluence_data,
            regime_analysis=regime_analysis,
            veto_active=_veto_active,
            veto_critical=_veto_critical,
            veto_reasons=_veto_reasons,
            historical_context=_build_historical_context(historical_patterns),
        )

        # Apply downgrade if verdict lowered the recommendation
        if verdict["recommendation"] != final_recommendation:
            final_recommendation = verdict["recommendation"]
            final_stars = verdict["stars"]
            result["recommendation"] = final_recommendation
            result["stars"] = final_stars

        result["verdict"] = verdict
    except Exception as e:
        print(f"Erro ao gerar verdict para {symbol}: {e}")

    return result


# ============================================
# ENDPOINTS
# ============================================


@app.route("/")
def home():
    """Main route - API information."""
    return jsonify(
        {
            "message": f"B3 Stock Analysis API - v{config.version}",
            "description": "Professional technical analysis system with 25+ indicators",
            "endpoints": {
                "/api/stocks-basic": "Basic data for all stocks (fast)",
                "/api/analyze-selected": "Full analysis on demand (POST)",
                "/api/ai-analysis-batch": "Batch AI analysis (POST)",
                "/api/stock/<symbol>": "Detailed stock analysis",
                "/api/ai-analysis/<symbol>": "Individual AI analysis",
            },
            "indicators": [
                "RSI",
                "MFI",
                "Stochastic",
                "MACD",
                "ADX",
                "SMA (9/20/50/200)",
                "EMA",
                "ATR",
                "Bollinger Bands",
                "OBV",
                "Fibonacci",
                "Support/Resistance",
                "Candlestick Patterns",
                "Divergences",
            ],
            "expert_techniques": [
                "Ichimoku Kinko Hyo (Goichi Hosoda)",
                "Wyckoff Analysis (Richard Wyckoff)",
                "Pivot Points (Standard, Fibonacci)",
            ],
            "advanced_analysis": [
                "Market Structure (HH/HL/LH/LL, BOS, CHOCH)",
                "Market Regime Detection",
                "Volume Profile (POC, VAH, VAL)",
                "Liquidity Zones & Stop Hunt",
                "Fair Value Gaps",
            ],
        }
    )


@app.route("/api/stocks-basic")
@require_auth
def get_stocks_basic():
    """
    Return basic stock data (fast loading) with pagination.

    Query params:
        - search: Search term (ticker or name)
        - limit: Result limit (default: 25, max: 100)
        - offset: Starting position in the list (default: 0)
    """
    try:
        search = request.args.get("search", "").strip()
        limit = min(int(request.args.get("limit", 25)), 100)
        offset = max(int(request.args.get("offset", 0)), 0)

        if search:
            stocks, total = search_stocks(search, limit, offset)
        else:
            stocks, total = get_top_stocks_by_volume(limit, offset)

        has_more = (offset + limit) < total

        return jsonify(
            {
                "success": True,
                "data": stocks,
                "totalStocks": total,
                "hasMore": has_more,
                "offset": offset,
                "limit": limit,
                "search": search if search else None,
                "timestamp": datetime.now().isoformat(),
            }
        )

    except Exception as e:
        print(f"Erro em stocks-basic: {e}")
        return jsonify({"success": False, "data": [], "error": str(e)}), 500


@app.route("/api/analyze-selected", methods=["POST"])
@require_auth
def analyze_selected():
    """
    Full technical analysis for selected stocks with pagination.

    Body:
        symbols: List of symbols to analyze
        page: Current page (default: 1)
        pageSize: Page size (default: 10, max: 10)
        interval: Time interval for analysis (15m, 1h, 1d) - default: 1d

    Response:
        data: List of analyses for current page
        pagination: {
            page: Current page
            pageSize: Page size
            totalItems: Total symbols sent
            totalPages: Total pages
            hasMore: Whether there are more pages
        }
    """
    try:
        data = request.json
        if not data:
            return jsonify({"success": False, "error": "Body JSON required"}), 400

        symbols = data.get("symbols", [])

        if not symbols:
            return jsonify({"success": False, "error": "Empty symbols list"}), 400

        # Get and validate interval
        interval = data.get("interval", "1d")
        valid_intervals = ["15m", "1h", "1d"]
        if interval not in valid_intervals:
            interval = "1d"

        # Normalize symbols
        all_symbols = [s.upper() for s in symbols]
        total_items = len(all_symbols)

        # Pagination
        page = max(1, int(data.get("page", 1)))
        page_size = min(
            int(data.get("pageSize", config.max_stocks_per_request)),
            config.max_stocks_per_request,
        )
        total_pages = (total_items + page_size - 1) // page_size  # Ceiling division

        # Calculate page indices
        start_idx = (page - 1) * page_size
        end_idx = min(start_idx + page_size, total_items)

        # Get symbols for current page
        page_symbols = all_symbols[start_idx:end_idx]

        analyzed_stocks = []

        def _analyze_one(symbol):
            """Analyze a single stock (runs in thread pool)."""
            try:
                stock_data = get_stock_data(symbol, interval)
                if stock_data:
                    analysis = analyze_stock(symbol, stock_data, interval=interval)
                    if analysis.get("valid"):
                        analysis.pop("indicators", None)
                        analysis["interval"] = interval
                        analysis["price"] = stock_data.get(
                            "current_price", analysis.get("price", 0)
                        )
                        analysis["change"] = stock_data.get("change", 0)
                        analysis["changePercent"] = stock_data.get("change_percent", 0)
                        analysis["volume"] = stock_data.get("volume", 0)
                        return analysis
            except Exception as e:
                print(f"Error analyzing {symbol}: {e}")
            return None

        # Parallel analysis with thread pool (5 concurrent requests)
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = {executor.submit(_analyze_one, sym): sym for sym in page_symbols}
            for future in as_completed(futures):
                result = future.result()
                if result:
                    analyzed_stocks.append(result)

        # Sort by score
        analyzed_stocks.sort(key=lambda x: x.get("score", 0), reverse=True)

        return jsonify(
            sanitize_for_json(
                {
                    "success": True,
                    "data": analyzed_stocks,
                    "pagination": {
                        "page": page,
                        "pageSize": page_size,
                        "totalItems": total_items,
                        "totalPages": total_pages,
                        "hasMore": page < total_pages,
                        "startIndex": start_idx,
                        "endIndex": end_idx,
                    },
                    "interval": interval,
                    "analyzedAt": datetime.now().isoformat(),
                    "totalAnalyzed": len(analyzed_stocks),
                }
            )
        )

    except Exception as e:
        print(f"Error in analyze-selected: {e}")
        import traceback

        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/stock/<symbol>")
@require_auth
def get_stock_detail(symbol: str):
    """
    Returns detailed analysis of a stock.

    Query params:
        interval: Time interval (15m, 1h, 1d) - default: 1d
    """
    symbol = symbol.upper()

    # Get and validate interval from query params
    interval = request.args.get("interval", "1d")
    valid_intervals = ["15m", "1h", "1d"]
    if interval not in valid_intervals:
        interval = "1d"

    try:
        data = get_stock_data(symbol, interval)

        if not data:
            return (
                jsonify(
                    {
                        "success": False,
                        "data": None,
                        "error": f"Stock {symbol} not found",
                    }
                ),
                404,
            )

        scanner_opp_id = request.args.get("scanner_opportunity_id", type=int)
        analysis = analyze_stock(symbol, data, interval=interval, scanner_opportunity_id=scanner_opp_id)

        if not analysis.get("valid"):
            return (
                jsonify(
                    {
                        "success": False,
                        "data": None,
                        "error": f"Dados insuficientes para {symbol}",
                    }
                ),
                400,
            )

        # Prepare history for chart
        # Number of candles varies by interval to show ~3 equivalent months
        history = data.get("history", [])
        price_history = []

        # Define number of candles based on the interval (~3 months of data)
        # 15m: ~500 candles = ~3 weeks of trading (32 candles/day * 15 business days)
        # 1h: ~500 candles = ~62 trading days (8 candles/day * 62 days)
        # 1d: 90 candles = 90 days (~3 months)
        chart_candle_limit = {
            "15m": 500,
            "1h": 500,
            "1d": 90,
        }.get(interval, 90)

        for h in history[-chart_candle_limit:]:
            date_val = h.get("date")

            # Determine the timestamp and the date string
            if isinstance(date_val, int):
                from datetime import datetime as dt

                timestamp = date_val
                # For intraday, include hour:minute; for daily, date only
                if interval in ["15m", "1h"]:
                    date_str = dt.fromtimestamp(date_val).strftime("%Y-%m-%d %H:%M")
                else:
                    date_str = dt.fromtimestamp(date_val).strftime("%Y-%m-%d")
            else:
                date_str = str(date_val)
                # Try to extract timestamp from the date string
                try:
                    from datetime import datetime as dt

                    timestamp = int(
                        dt.fromisoformat(date_str.replace("Z", "+00:00")).timestamp()
                    )
                except Exception:
                    timestamp = 0

            price_history.append(
                {
                    "date": date_str,
                    "timestamp": timestamp,
                    "open": h.get("open", h.get("close", 0)),
                    "high": h.get("high", h.get("close", 0)),
                    "low": h.get("low", h.get("close", 0)),
                    "close": h.get("close", 0),
                    "volume": h.get("volume", 0),
                }
            )

        # Extract advanced analysis (if available)
        advanced = analysis.get("advancedAnalysis", {})

        # Prepare response structure expected by frontend
        # Use current_price and change_percent from the data object (real-time API data)
        # instead of the values calculated from history
        response_data = {
            "ticker": analysis["ticker"],
            "name": analysis.get("name", analysis["ticker"]),
            "sector": analysis.get("sector", "Outros"),
            "price": data.get("current_price", analysis.get("price", 0)),
            "change": data.get("change", 0),
            "changePercent": data.get("change_percent", 0),
            "volume": data.get("volume", 0),
            # Analysis object (expected by frontend)
            "analysis": {
                "recommendation": analysis.get("recommendation", "AGUARDAR"),
                "overallRisk": analysis.get(
                    "overallRisk", analysis.get("riskLevel", "MEDIO")
                ),
                "riskLevel": analysis.get("riskLevel", "MEDIO"),
                "score": analysis.get("score", 0),
                "stars": analysis.get("stars", 0),
                "confidence": analysis.get("confidence", 50),
                "trend": analysis.get("trend", "LATERAL"),
                "trendStrength": analysis.get("verdict", {}).get("trendStrength", "FRACO"),
                "riskFactors": analysis.get("riskFactors", []),
                "entry": analysis.get("price", 0),
                "target1": analysis.get("target1", 0),
                "target2": analysis.get("target2", 0),
                "stopLoss": analysis.get("stopLoss", 0),
                "riskReward": analysis.get("riskReward", 0),
                "timeEstimate": analysis.get("timeEstimate", "5-10 dias"),
                "signals": {
                    "bullish": analysis.get("bullishSignals", []),
                    "bearish": analysis.get("bearishSignals", []),
                    "neutral": analysis.get("neutralSignals", []),
                },
                "categoryScores": analysis.get("categoryScores", {}),
                "verdict": analysis.get("verdict"),
            },
            # Indicators object (expected by frontend)
            "indicators": {
                "rsi": analysis.get("rsi", 50),
                "mfi": analysis.get("mfi", 50),
                "stochK": analysis.get("stochK", 50),
                "stochD": analysis.get("stochD", 50),
                "adx": analysis.get("adx", 25),
                "plusDI": analysis.get("plusDI", 25),
                "minusDI": analysis.get("minusDI", 25),
                "macd": analysis.get("macd", 0),
                "macdSignal": analysis.get("macdSignal", 0),
                "macdHistogram": analysis.get("macdHistogram", 0),
                "sma20": analysis.get("sma20", 0),
                "sma50": analysis.get("sma50", 0),
                "sma200": analysis.get("sma200", 0),
                "ema9": analysis.get("ema9", 0),
                "distSma20": analysis.get("distSma20", 0),
                "distSma200": analysis.get("distSma200", 0),
                "atr": analysis.get("atr", 0),
                "volatility": analysis.get("volatility", 0),
                "bbPosition": analysis.get("bbPosition", 50),
                "bollingerUpper": analysis.get("indicators", {}).get("bbUpper", 0),
                "bollingerMiddle": analysis.get("indicators", {}).get("bbMiddle", 0),
                "bollingerLower": analysis.get("indicators", {}).get("bbLower", 0),
                "volumeRatio": analysis.get("volumeRatio", 1),
                "obvTrend": analysis.get("obvTrend", "NEUTRAL"),
                "fibonacci": analysis.get("fibonacci", {}),
                "supports": analysis.get("supports", []),
                "resistances": analysis.get("resistances", []),
            },
            # Candlestick patterns
            "patterns": analysis.get("patterns", []),
            # Price history for chart
            "history": price_history,
            # Advanced Analysis (if available)
            "advancedAnalysis": advanced if advanced else None,
            # Composite Score (technical + fundamental)
            "compositeScore": analysis.get("compositeScore"),
            # Confluence data (CSS)
            "confluence": analysis.get("confluence"),
            # Macro context (IBOV, USD, sector impact)
            "macroContext": analysis.get("macroContext"),
            # Historical patterns
            "historicalPatterns": analysis.get("historicalPatterns"),
            # Institutional flow
            "institutionalFlow": analysis.get("institutionalFlow"),
            # Smart Trade Plan (context + strategies)
            "smartTradePlan": analysis.get("smartTradePlan"),
            # Interval info
            "interval": interval,
            "range": data.get("range", "6mo"),
        }

        # We don't overwrite the volume here - we already use data.get("volume", 0) above
        # which contains the real-time volume from the API

        return jsonify(
            sanitize_for_json(
                {
                    "success": True,
                    "data": response_data,
                }
            )
        )

    except Exception as e:
        print(f"Erro em stock detail: {e}")
        import traceback

        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/ai-analysis/<symbol>")
@require_auth
def get_ai_analysis(symbol: str):
    """
    AI analysis for a stock using all available advanced data.

    Includes:
    - Market Structure (HH/HL/LH/LL, BOS, CHOCH)
    - Wyckoff Analysis (fases, eventos)
    - Fair Value Gaps
    - Liquidity Zones
    - Volume Profile
    - Divergences
    - Advanced Score with confluences
    - Trade Suggestion
    """
    from core.features import feature_available, Feature

    if not feature_available(Feature.AI_ANALYSIS):
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Análise com IA requer plano Premium",
                    "code": "FEATURE_LOCKED",
                }
            ),
            403,
        )

    symbol = symbol.upper()

    try:
        data = get_stock_data(symbol)

        if not data:
            return (
                jsonify({"success": False, "error": f"Ação {symbol} não encontrada"}),
                404,
            )

        # Run full analysis including advanced analyses
        analysis = analyze_stock(symbol, data, include_advanced=True)

        if not analysis.get("valid"):
            return jsonify({"success": False, "error": "Dados insuficientes"}), 400

        # Extract advanced analyses
        advanced = analysis.get("advancedAnalysis", {})
        indicators = analysis.get("indicators", {})

        # Prepare basic signals
        signals_dict = {
            "score": analysis.get("score", 0),
            "recommendation": analysis.get("recommendation", "AGUARDAR"),
            "risk_level": analysis.get("riskLevel", "MEDIO"),
            "confidence": analysis.get("confidence", 50),
            "bullish_signals": analysis.get("bullishSignals", []),
            "bearish_signals": analysis.get("bearishSignals", []),
        }

        # Extract individual advanced analyses
        structure_analysis = advanced.get("market_structure", {})
        regime_analysis = advanced.get("market_regime", {})
        wyckoff_analysis = advanced.get("wyckoff", {})
        fvg_analysis = advanced.get("fvg", {})
        liquidity_analysis = advanced.get("liquidity", {})
        volume_profile = advanced.get("volume_profile", {})
        advanced_score = advanced.get("advanced_score", {})
        trade_suggestion = advanced.get("trade_suggestion", {})

        # Prepare divergence data
        divergence_data = {
            "rsi_divergence": indicators.get("rsiDivergence", "NONE"),
            "rsi_divergence_strength": 0,
            "macd_divergence": "NONE",
            "macd_divergence_strength": 0,
            "obv_divergence": indicators.get("obvDivergenceType", "NONE"),
            "score": 0,
        }

        # Fetch fundamental data for the AI prompt
        fundamental_raw = None
        fundamental_scoring = analysis.get("fundamentalData")
        try:
            from services.fundamental_service import get_fundamental_data as get_fund_data
            fund_obj = get_fund_data(symbol)
            if fund_obj:
                fundamental_raw = fund_obj.to_dict()
        except Exception as e:
            print(f"Erro ao buscar dados fundamentalistas para prompt IA de {symbol}: {e}")

        # Fetch recent news
        news_data = None
        try:
            from services.news_service import get_stock_news
            company_name = analysis.get("info", {}).get("shortName", "") or analysis.get("info", {}).get("longName", "")
            news_result = get_stock_news(symbol, company_name)
            if news_result and news_result.get("article_count", 0) > 0:
                news_data = news_result
        except Exception as e:
            print(f"[AI] Erro ao buscar noticias de {symbol}: {e}")

        # Generate complete prompt with all data
        prompt = generate_comprehensive_ai_prompt(
            symbol=symbol,
            indicators=indicators,
            signals=signals_dict,
            structure_analysis=structure_analysis,
            regime_analysis=regime_analysis,
            wyckoff_analysis=wyckoff_analysis,
            fvg_analysis=fvg_analysis,
            liquidity_analysis=liquidity_analysis,
            volume_profile=volume_profile,
            divergence_data=divergence_data,
            advanced_score=advanced_score,
            trade_suggestion=trade_suggestion,
            verdict=analysis.get("verdict"),
            fundamental_data=fundamental_raw,
            fundamental_scoring=fundamental_scoring,
            news_data=news_data,
        )

        # Call AI
        ai_service = AIService()
        ai_result = ai_service.analyze(prompt)

        # Validate and normalize AI response
        ai_data = ai_result.get("data")
        if ai_data:
            ai_data = validate_ai_response(ai_data)
            # Automatically compute concordancia_sistema by comparing recommendations
            ai_rec = ai_data.get("recomendacao", "AGUARDAR")
            sys_rec = analysis.get("recommendation", "AGUARDAR")
            ai_data["concordancia_sistema"] = _check_ai_agreement(ai_rec, sys_rec)
            if not ai_data["concordancia_sistema"]:
                ai_data["justificativa_discordancia"] = (
                    f"IA recomenda {ai_rec} enquanto a análise técnica indica {sys_rec}"
                )
            else:
                ai_data["justificativa_discordancia"] = None

        # Prepare response with calculated data for comparison
        calculated_analysis = {
            "score": analysis.get("score", 0),
            "advancedScore": advanced_score.get(
                "final_score", analysis.get("score", 0)
            ),
            "recommendation": analysis.get("recommendation", "AGUARDAR"),
            "finalRecommendation": advanced.get(
                "final_recommendation", analysis.get("recommendation", "AGUARDAR")
            ),
            "riskLevel": analysis.get("riskLevel", "MEDIO"),
            "confidence": analysis.get("confidence", 50),
            "riskFactors": analysis.get("riskFactors", []),
            "confluenceFactors": advanced_score.get("confluence_factors", []),
            "advancedRiskFactors": advanced_score.get("risk_factors", []),
            "tradeSuggestion": trade_suggestion,
            "structureType": structure_analysis.get("structure_type", "INDEFINIDO"),
            "wyckoffPhase": (
                wyckoff_analysis.get("phase", "INDEFINIDO")
                if isinstance(wyckoff_analysis, dict)
                else "INDEFINIDO"
            ),
            "regimeType": regime_analysis.get("type", "INDEFINIDO"),
        }

        return jsonify(
            sanitize_for_json(
                {
                    "success": True,
                    "data": {
                        "ticker": symbol,
                        "calculatedAnalysis": calculated_analysis,
                        "aiAnalysis": ai_data,
                        "aiError": (
                            ai_result.get("error")
                            if not ai_result.get("success")
                            else None
                        ),
                        "promptUsed": "comprehensive_v2",
                        "promptLength": len(prompt),
                        "debugPrompt": prompt if not ai_result.get("success") else None,
                    },
                    "analyzedAt": datetime.now().isoformat(),
                }
            )
        )

    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/ai-analysis-batch", methods=["POST"])
@require_auth
def ai_analysis_batch():
    """
    AI analysis for multiple stocks using complete advanced data.

    Body:
        symbols: List of symbols to analyze (max: config.max_ai_batch)
    """
    try:
        data = request.json
        if not data:
            return jsonify({"success": False, "error": "Body JSON obrigatório"}), 400

        symbols = data.get("symbols", [])

        if not symbols:
            return jsonify({"success": False, "error": "Lista de símbolos vazia"}), 400

        # Limit to 5 stocks
        symbols = [s.upper() for s in symbols[: config.max_ai_batch]]

        results = []
        ai_service = AIService()

        for symbol in symbols:
            try:
                stock_data = get_stock_data(symbol)

                if not stock_data:
                    results.append(
                        {
                            "ticker": symbol,
                            "success": False,
                            "error": "Ação não encontrada",
                        }
                    )
                    continue

                # Run full analysis including advanced analyses
                analysis = analyze_stock(symbol, stock_data, include_advanced=True)

                if not analysis.get("valid"):
                    results.append(
                        {
                            "ticker": symbol,
                            "success": False,
                            "error": "Dados insuficientes",
                        }
                    )
                    continue

                # Extract advanced analyses
                advanced = analysis.get("advancedAnalysis", {})
                indicators = analysis.get("indicators", {})

                signals_dict = {
                    "score": analysis.get("score", 0),
                    "recommendation": analysis.get("recommendation", "AGUARDAR"),
                    "risk_level": analysis.get("riskLevel", "MEDIO"),
                    "confidence": analysis.get("confidence", 50),
                    "bullish_signals": analysis.get("bullishSignals", []),
                    "bearish_signals": analysis.get("bearishSignals", []),
                }

                # Extract individual advanced analyses
                structure_analysis = advanced.get("market_structure", {})
                regime_analysis = advanced.get("market_regime", {})
                wyckoff_analysis = advanced.get("wyckoff", {})
                fvg_analysis = advanced.get("fvg", {})
                liquidity_analysis = advanced.get("liquidity", {})
                volume_profile = advanced.get("volume_profile", {})
                advanced_score = advanced.get("advanced_score", {})
                trade_suggestion = advanced.get("trade_suggestion", {})

                # Prepare divergence data
                divergence_data = {
                    "rsi_divergence": indicators.get("rsiDivergence", "NONE"),
                    "obv_divergence": indicators.get("obvDivergenceType", "NONE"),
                }

                # Fetch fundamental data for the AI prompt
                fundamental_raw = None
                fundamental_scoring = analysis.get("fundamentalData")
                try:
                    from services.fundamental_service import get_fundamental_data as get_fund_data
                    fund_obj = get_fund_data(symbol)
                    if fund_obj:
                        fundamental_raw = fund_obj.to_dict()
                except Exception:
                    pass

                # Fetch recent news
                news_data = None
                try:
                    from services.news_service import get_stock_news
                    company_name = analysis.get("info", {}).get("shortName", "") or analysis.get("info", {}).get("longName", "")
                    news_result = get_stock_news(symbol, company_name)
                    if news_result and news_result.get("article_count", 0) > 0:
                        news_data = news_result
                except Exception:
                    pass

                # Generate complete prompt
                prompt = generate_comprehensive_ai_prompt(
                    symbol=symbol,
                    indicators=indicators,
                    signals=signals_dict,
                    structure_analysis=structure_analysis,
                    regime_analysis=regime_analysis,
                    wyckoff_analysis=wyckoff_analysis,
                    fvg_analysis=fvg_analysis,
                    liquidity_analysis=liquidity_analysis,
                    volume_profile=volume_profile,
                    divergence_data=divergence_data,
                    advanced_score=advanced_score,
                    trade_suggestion=trade_suggestion,
                    verdict=analysis.get("verdict"),
                    fundamental_data=fundamental_raw,
                    fundamental_scoring=fundamental_scoring,
                    news_data=news_data,
                )

                ai_result = ai_service.analyze(prompt)

                # Validate response
                ai_data = ai_result.get("data")
                if ai_data:
                    ai_data = validate_ai_response(ai_data)
                    # Automatically compute concordancia_sistema
                    ai_rec = ai_data.get("recomendacao", "AGUARDAR")
                    sys_rec = analysis.get("recommendation", "AGUARDAR")
                    ai_data["concordancia_sistema"] = _check_ai_agreement(ai_rec, sys_rec)
                    if not ai_data["concordancia_sistema"]:
                        ai_data["justificativa_discordancia"] = (
                            f"IA recomenda {ai_rec} enquanto a análise técnica indica {sys_rec}"
                        )
                    else:
                        ai_data["justificativa_discordancia"] = None

                results.append(
                    sanitize_for_json(
                        {
                            "ticker": symbol,
                            "success": True,
                            "calculatedAnalysis": {
                                "score": analysis.get("score", 0),
                                "advancedScore": advanced_score.get(
                                    "final_score", analysis.get("score", 0)
                                ),
                                "recommendation": analysis.get(
                                    "recommendation", "AGUARDAR"
                                ),
                                "finalRecommendation": advanced.get(
                                    "final_recommendation",
                                    analysis.get("recommendation", "AGUARDAR"),
                                ),
                                "riskLevel": analysis.get("riskLevel", "MEDIO"),
                                "structureType": structure_analysis.get(
                                    "structure_type", "INDEFINIDO"
                                ),
                                "wyckoffPhase": (
                                    wyckoff_analysis.get("phase", "INDEFINIDO")
                                    if isinstance(wyckoff_analysis, dict)
                                    else "INDEFINIDO"
                                ),
                            },
                            "aiAnalysis": ai_data,
                            "aiError": (
                                ai_result.get("error")
                                if not ai_result.get("success")
                                else None
                            ),
                        }
                    )
                )

            except Exception as e:
                results.append({"ticker": symbol, "success": False, "error": str(e)})

        return jsonify(
            {
                "success": True,
                "data": results,
                "analyzedAt": datetime.now().isoformat(),
                "totalAnalyzed": len([r for r in results if r.get("success")]),
                "promptVersion": "comprehensive_v2",
            }
        )

    except Exception as e:
        print(f"Erro em ai-analysis-batch: {e}")
        import traceback

        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/generate-prompt/<symbol>")
@require_auth
def generate_prompt_endpoint(symbol: str):
    """
    Generate a complete prompt for external use (Claude Desktop, etc).

    Return the complete prompt with all advanced analysis data
    to be used in external AI interfaces.
    """
    symbol = symbol.upper()

    try:
        data = get_stock_data(symbol)
        if not data:
            return jsonify({"success": False, "error": "Ação não encontrada"}), 404

        # Run full analysis
        analysis = analyze_stock(symbol, data, include_advanced=True)
        if not analysis.get("valid"):
            return jsonify({"success": False, "error": "Dados insuficientes"}), 400

        # Extract advanced analyses
        advanced = analysis.get("advancedAnalysis", {})
        indicators = analysis.get("indicators", {})

        signals_dict = {
            "score": analysis.get("score", 0),
            "recommendation": analysis.get("recommendation", "AGUARDAR"),
            "risk_level": analysis.get("riskLevel", "MEDIO"),
            "confidence": analysis.get("confidence", 50),
            "bullish_signals": analysis.get("bullishSignals", []),
            "bearish_signals": analysis.get("bearishSignals", []),
        }

        # Extract individual advanced analyses
        structure_analysis = advanced.get("market_structure", {})
        regime_analysis = advanced.get("market_regime", {})
        wyckoff_analysis = advanced.get("wyckoff", {})
        fvg_analysis = advanced.get("fvg", {})
        liquidity_analysis = advanced.get("liquidity", {})
        volume_profile = advanced.get("volume_profile", {})
        advanced_score = advanced.get("advanced_score", {})
        trade_suggestion = advanced.get("trade_suggestion", {})

        # Prepare divergence data
        divergence_data = {
            "rsi_divergence": indicators.get("rsiDivergence", "NONE"),
            "obv_divergence": indicators.get("obvDivergenceType", "NONE"),
        }

        # Generate complete prompt
        prompt = generate_comprehensive_ai_prompt(
            symbol=symbol,
            indicators=indicators,
            signals=signals_dict,
            structure_analysis=structure_analysis,
            regime_analysis=regime_analysis,
            wyckoff_analysis=wyckoff_analysis,
            fvg_analysis=fvg_analysis,
            liquidity_analysis=liquidity_analysis,
            volume_profile=volume_profile,
            divergence_data=divergence_data,
            advanced_score=advanced_score,
            trade_suggestion=trade_suggestion,
            verdict=analysis.get("verdict"),
        )

        return jsonify(
            sanitize_for_json(
                {
                    "success": True,
                    "data": {
                        "ticker": symbol,
                        "prompt": prompt,
                        "promptLength": len(prompt),
                        "promptVersion": "comprehensive_v2",
                        "calculatedScore": analysis.get("score", 0),
                        "advancedScore": advanced_score.get(
                            "final_score", analysis.get("score", 0)
                        ),
                        "calculatedRecommendation": analysis.get(
                            "recommendation", "AGUARDAR"
                        ),
                        "finalRecommendation": advanced.get(
                            "final_recommendation",
                            analysis.get("recommendation", "AGUARDAR"),
                        ),
                        "structureType": structure_analysis.get(
                            "structure_type", "INDEFINIDO"
                        ),
                        "wyckoffPhase": (
                            wyckoff_analysis.get("phase", "INDEFINIDO")
                            if isinstance(wyckoff_analysis, dict)
                            else "INDEFINIDO"
                        ),
                    },
                }
            )
        )

    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================
# AUTH ENDPOINTS
# ============================================

# Global instance of the authentication service
auth_service = AuthService()


def handle_auth_error(e: Exception):
    """Handle authentication exceptions and return an appropriate response."""
    if isinstance(e, (TokenNotFoundError, TokenExpiredError, TokenAlreadyUsedError)):
        return jsonify({"success": False, **e.to_dict()}), 400
    elif isinstance(e, UserNotActiveError):
        return jsonify({"success": False, **e.to_dict()}), 403
    elif isinstance(e, AuthenticationError):
        return jsonify({"success": False, **e.to_dict()}), 401
    else:
        return jsonify({"success": False, "error": str(e), "code": "AUTH_ERROR"}), 500


@app.route("/api/auth/register", methods=["POST"])
def register():
    """
    Register a new user and send a magic link.

    Body:
        email: User email (required)
        name: Full name (required)
        phone: Phone (required)
        birthDate: Date of birth YYYY-MM-DD (required)

    Returns:
        201: User created + email sent
        400: Invalid fields or email already exists
    """
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "Body JSON obrigatório"}), 400

    email = data.get("email", "").strip().lower()
    name = data.get("name", "").strip()
    phone = data.get("phone", "").strip()
    birth_date = data.get("birthDate", "").strip()

    # Basic email validation
    if not email or "@" not in email:
        return (
            jsonify(
                {"success": False, "error": "Email inválido", "code": "INVALID_EMAIL"}
            ),
            400,
        )

    try:
        user, message = auth_service.register_user(
            email=email,
            name=name,
            phone=phone,
            birth_date=birth_date,
        )

        return (
            jsonify(
                {
                    "success": True,
                    "message": message,
                    "data": {
                        "id": user.id,
                        "email": user.email,
                        "name": user.name,
                    },
                }
            ),
            201,
        )

    except ValueError as e:
        # Validation failed (empty fields or email already exists)
        return (
            jsonify({"success": False, "error": str(e), "code": "VALIDATION_ERROR"}),
            400,
        )
    except Exception as e:
        print(f"Erro ao registrar usuário: {e}")
        import traceback

        traceback.print_exc()
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Erro ao criar conta. Tente novamente.",
                    "code": "REGISTER_ERROR",
                }
            ),
            500,
        )


@app.route("/api/auth/request-login", methods=["POST"])
def request_login():
    """
    Request a magic link for login (existing users only).

    Body:
        email: Email of the registered user

    Returns:
        200: Email sent successfully
        400: Invalid email
        404: Email not registered
    """
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "Body JSON obrigatório"}), 400

    email = data.get("email", "").strip().lower()

    if not email or "@" not in email:
        return (
            jsonify(
                {"success": False, "error": "Email inválido", "code": "INVALID_EMAIL"}
            ),
            400,
        )

    try:
        success, message = auth_service.request_magic_link(email)

        if success:
            return jsonify(
                {
                    "success": True,
                    "message": message,
                }
            )
        else:
            return (
                jsonify({"success": False, "error": message, "code": "EMAIL_ERROR"}),
                500,
            )

    except UserNotFoundError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Email não cadastrado. Faça seu registro primeiro.",
                    "code": "USER_NOT_FOUND",
                }
            ),
            404,
        )
    except UserNotActiveError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Conta desativada. Entre em contato com o suporte.",
                    "code": "USER_INACTIVE",
                }
            ),
            403,
        )
    except Exception as e:
        print(f"Erro ao solicitar login: {e}")
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Erro ao enviar email. Tente novamente.",
                    "code": "EMAIL_ERROR",
                }
            ),
            500,
        )


@app.route("/api/auth/verify-token", methods=["POST"])
def verify_token():
    """
    Verify a magic link token and return a JWT.

    Body:
        token: Magic link token

    Returns:
        200: JWT + user data
        400: Token invalid/expired/already used
    """
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "Body JSON obrigatório"}), 400

    token = data.get("token", "").strip()

    if not token:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Token não fornecido",
                    "code": "MISSING_TOKEN",
                }
            ),
            400,
        )

    try:
        user, jwt_token = auth_service.verify_magic_link(token)

        return jsonify(
            {
                "success": True,
                "data": {
                    "token": jwt_token,
                    "user": {
                        "id": user.id,
                        "email": user.email,
                        "name": user.name,
                    },
                },
            }
        )

    except TokenNotFoundError:
        return (
            jsonify(
                {"success": False, "error": "Link inválido", "code": "TOKEN_NOT_FOUND"}
            ),
            400,
        )
    except TokenExpiredError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Link expirado. Solicite um novo.",
                    "code": "TOKEN_EXPIRED",
                }
            ),
            400,
        )
    except TokenAlreadyUsedError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Este link já foi utilizado",
                    "code": "TOKEN_ALREADY_USED",
                }
            ),
            400,
        )
    except Exception as e:
        print(f"Erro ao verificar token: {e}")
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Erro ao verificar token",
                    "code": "VERIFY_ERROR",
                }
            ),
            500,
        )


@app.route("/api/auth/me", methods=["GET"])
@require_auth
def get_me():
    """
    Return data of the authenticated user.

    Headers:
        Authorization: Bearer <JWT>

    Returns:
        200: User data
    """
    user_id = get_current_user_id()
    user = auth_service.get_user_by_id(user_id)

    if not user:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Usuário não encontrado",
                    "code": "USER_NOT_FOUND",
                }
            ),
            404,
        )

    # Date fields may be string or datetime, depending on how they were stored
    created_at = user.created_at
    last_login_at = user.last_login_at

    # If datetime, convert to string
    if created_at and hasattr(created_at, "isoformat"):
        created_at = created_at.isoformat()
    if last_login_at and hasattr(last_login_at, "isoformat"):
        last_login_at = last_login_at.isoformat()

    return jsonify(
        {
            "success": True,
            "data": {
                "id": user.id,
                "email": user.email,
                "name": user.name,
                "phone": user.phone,
                "birthDate": user.birth_date,
                "createdAt": created_at,
                "lastLoginAt": last_login_at,
            },
        }
    )


@app.route("/api/auth/logout", methods=["POST"])
@require_auth
def logout():
    """
    User logout.

    Note: Since we use stateless JWT, logout is done on the frontend
    by removing the token. This endpoint can be used for future invalidation
    or logging.
    """
    user_info = get_current_user()
    email = user_info.get("email") if user_info else "unknown"
    print(f"🚪 User {email} logged out")

    return jsonify({"success": True, "message": "Logout realizado com sucesso"})


@app.route("/api/auth/update-profile", methods=["PUT"])
@require_auth
def update_profile():
    """
    Update the user profile.

    Body:
        name: New name (optional)
        phone: New phone (optional)
        birthDate: New date of birth (optional)
    """
    user_id = get_current_user_id()
    data = request.json

    if not data:
        return jsonify({"success": False, "error": "Body JSON obrigatório"}), 400

    name = data.get("name")
    phone = data.get("phone")
    birth_date = data.get("birthDate")

    # Check whether there is anything to update
    if name is not None or phone is not None or birth_date is not None:
        updated_user = auth_service.update_user_profile(
            user_id=user_id,
            name=name,
            phone=phone,
            birth_date=birth_date,
        )
        if updated_user:
            return jsonify(
                {
                    "success": True,
                    "data": {
                        "id": updated_user.id,
                        "email": updated_user.email,
                        "name": updated_user.name,
                        "phone": updated_user.phone,
                        "birthDate": updated_user.birth_date,
                    },
                }
            )

    return jsonify({"success": True, "message": "Nenhuma alteração realizada"})


# ============================================
# SIMULATOR ENDPOINTS (Protected)
# ============================================

# Global instance of the simulation service
simulator_service = SimulatorService()


def handle_simulator_error(e: Exception):
    """Handle simulator exceptions and return an appropriate response."""
    if isinstance(e, (PortfolioNotFoundError, TradeNotFoundError)):
        return jsonify({"success": False, **e.to_dict()}), 404
    elif isinstance(
        e, (InsufficientFundsError, InsufficientPositionError, ValidationError)
    ):
        return jsonify({"success": False, **e.to_dict()}), 400
    elif isinstance(e, SimulatorException):
        return jsonify({"success": False, **e.to_dict()}), 400
    else:
        return (
            jsonify({"success": False, "error": str(e), "code": "INTERNAL_ERROR"}),
            500,
        )


# --- Portfolios ---


@app.route("/api/simulator/portfolios", methods=["GET"])
@require_auth
def list_portfolios():
    """List all simulation portfolios of the authenticated user."""
    try:
        user_id = get_current_user_id()
        portfolios = simulator_service.list_portfolios(user_id=user_id)
        return jsonify(
            {
                "success": True,
                "data": [p.to_dict() for p in portfolios],
                "total": len(portfolios),
            }
        )
    except Exception as e:
        return handle_simulator_error(e)


@app.route("/api/simulator/portfolios", methods=["POST"])
@require_auth
def create_portfolio():
    """Create a new simulation portfolio for the authenticated user."""
    try:
        user_id = get_current_user_id()
        data = request.json
        if not data:
            return jsonify({"success": False, "error": "Body JSON obrigatório"}), 400

        portfolio = simulator_service.create_portfolio(
            name=data.get("name", ""),
            initial_capital=float(data.get("initialCapital", 0)),
            description=data.get("description"),
            user_id=user_id,
        )

        return (
            jsonify(
                {
                    "success": True,
                    "data": portfolio.to_dict(),
                }
            ),
            201,
        )

    except Exception as e:
        return handle_simulator_error(e)


@app.route("/api/simulator/portfolios/<portfolio_id>", methods=["GET"])
@require_auth
def get_portfolio(portfolio_id: str):
    """Return details of a portfolio of the authenticated user."""
    try:
        user_id = get_current_user_id()
        portfolio = simulator_service.get_portfolio(portfolio_id, user_id=user_id)
        return jsonify(
            {
                "success": True,
                "data": portfolio.to_dict(),
            }
        )
    except Exception as e:
        return handle_simulator_error(e)


@app.route("/api/simulator/portfolios/<portfolio_id>", methods=["PUT"])
@require_auth
def update_portfolio(portfolio_id: str):
    """Update a portfolio of the authenticated user."""
    try:
        user_id = get_current_user_id()
        data = request.json
        if not data:
            return jsonify({"success": False, "error": "Body JSON obrigatório"}), 400

        portfolio = simulator_service.update_portfolio(
            portfolio_id=portfolio_id,
            name=data.get("name"),
            description=data.get("description"),
            initial_capital=(
                float(data["initialCapital"]) if "initialCapital" in data else None
            ),
            user_id=user_id,
        )

        return jsonify(
            {
                "success": True,
                "data": portfolio.to_dict(),
            }
        )

    except Exception as e:
        return handle_simulator_error(e)


@app.route("/api/simulator/portfolios/<portfolio_id>", methods=["DELETE"])
@require_auth
def delete_portfolio(portfolio_id: str):
    """Remove a portfolio and all its trades for the authenticated user."""
    try:
        user_id = get_current_user_id()
        simulator_service.delete_portfolio(portfolio_id, user_id=user_id)
        return jsonify(
            {
                "success": True,
                "message": "Carteira removida com sucesso",
            }
        )
    except Exception as e:
        return handle_simulator_error(e)


# --- Trades ---


@app.route("/api/simulator/portfolios/<portfolio_id>/trades", methods=["GET"])
@require_auth
def list_trades(portfolio_id: str):
    """List trades of a portfolio of the authenticated user."""
    try:
        user_id = get_current_user_id()
        ticker = request.args.get("ticker")
        trade_type = request.args.get("tradeType")
        limit = request.args.get("limit", type=int)

        trades = simulator_service.list_trades(
            portfolio_id=portfolio_id,
            ticker=ticker,
            trade_type=trade_type,
            limit=limit,
            user_id=user_id,
        )

        return jsonify(
            {
                "success": True,
                "data": [t.to_dict() for t in trades],
                "total": len(trades),
            }
        )

    except Exception as e:
        return handle_simulator_error(e)


@app.route("/api/simulator/portfolios/<portfolio_id>/trades", methods=["POST"])
@require_auth
def create_trade(portfolio_id: str):
    """Record a new buy or sell trade for the authenticated user."""
    try:
        user_id = get_current_user_id()
        data = request.json
        if not data:
            return jsonify({"success": False, "error": "Body JSON obrigatório"}), 400

        trade = simulator_service.create_trade(
            portfolio_id=portfolio_id,
            ticker=data.get("ticker", ""),
            trade_type=data.get("tradeType", "BUY"),
            quantity=int(data.get("quantity", 0)),
            price=float(data.get("price", 0)),
            fees=float(data.get("fees", 0)),
            notes=data.get("notes"),
            executed_at=data.get("executedAt"),
            validate_funds=data.get("validateFunds", True),
            user_id=user_id,
        )

        return (
            jsonify(
                {
                    "success": True,
                    "data": trade.to_dict(),
                }
            ),
            201,
        )

    except Exception as e:
        return handle_simulator_error(e)


@app.route("/api/simulator/trades/<trade_id>", methods=["GET"])
@require_auth
def get_trade(trade_id: str):
    """Return details of a trade of the authenticated user."""
    try:
        user_id = get_current_user_id()
        trade = simulator_service.get_trade(trade_id, user_id=user_id)
        return jsonify(
            {
                "success": True,
                "data": trade.to_dict(),
            }
        )
    except Exception as e:
        return handle_simulator_error(e)


@app.route("/api/simulator/trades/<trade_id>", methods=["DELETE"])
@require_auth
def delete_trade(trade_id: str):
    """Remove a trade of the authenticated user."""
    try:
        user_id = get_current_user_id()
        simulator_service.delete_trade(trade_id, user_id=user_id)
        return jsonify(
            {
                "success": True,
                "message": "Operação removida com sucesso",
            }
        )
    except Exception as e:
        return handle_simulator_error(e)


# --- Positions & Summary ---


@app.route("/api/simulator/portfolios/<portfolio_id>/positions", methods=["GET"])
@require_auth
def get_positions(portfolio_id: str):
    """Return current positions of a portfolio with P&L for the authenticated user."""
    try:
        user_id = get_current_user_id()
        positions = simulator_service.get_positions_with_pl(
            portfolio_id, user_id=user_id
        )

        return jsonify(
            {
                "success": True,
                "data": [p.to_dict() for p in positions],
                "total": len(positions),
                "updatedAt": datetime.now().isoformat(),
            }
        )

    except Exception as e:
        return handle_simulator_error(e)


@app.route("/api/simulator/portfolios/<portfolio_id>/summary", methods=["GET"])
@require_auth
def get_portfolio_summary(portfolio_id: str):
    """Return consolidated summary of a portfolio of the authenticated user."""
    try:
        user_id = get_current_user_id()
        summary = simulator_service.get_portfolio_summary(portfolio_id, user_id=user_id)

        return jsonify(
            {
                "success": True,
                "data": summary.to_dict(),
            }
        )

    except Exception as e:
        return handle_simulator_error(e)


# --- Realized Trades ---


@app.route("/api/simulator/portfolios/<portfolio_id>/realized", methods=["GET"])
@require_auth
def get_realized_trades(portfolio_id: str):
    """Return realized sell trades with calculated P&L."""
    try:
        user_id = get_current_user_id()
        realized = simulator_service.get_realized_trades(
            portfolio_id, user_id=user_id
        )

        return jsonify(
            {
                "success": True,
                "data": realized,
                "total": len(realized),
            }
        )

    except Exception as e:
        return handle_simulator_error(e)


# --- Utilities ---


@app.route("/api/simulator/validate-ticker/<ticker>", methods=["GET"])
def validate_ticker(ticker: str):
    """Check whether a ticker exists on B3."""
    try:
        is_valid = simulator_service.validate_ticker(ticker)
        current_price = (
            simulator_service.get_current_price(ticker) if is_valid else None
        )

        return jsonify(
            {
                "success": True,
                "data": {
                    "ticker": ticker.upper(),
                    "valid": is_valid,
                    "currentPrice": current_price,
                },
            }
        )

    except Exception as e:
        return handle_simulator_error(e)


@app.route("/api/simulator/current-price/<ticker>", methods=["GET"])
def get_current_price(ticker: str):
    """Return the current price of a ticker."""
    try:
        price = simulator_service.get_current_price(ticker)

        if price is None:
            return (
                jsonify(
                    {
                        "success": False,
                        "error": f"Preço não encontrado para {ticker}",
                        "code": "PRICE_NOT_FOUND",
                    }
                ),
                404,
            )

        return jsonify(
            {
                "success": True,
                "data": {
                    "ticker": ticker.upper(),
                    "price": price,
                    "updatedAt": datetime.now().isoformat(),
                },
            }
        )

    except Exception as e:
        return handle_simulator_error(e)


# ============================================
# UTILITY ENDPOINTS
# ============================================


@app.route("/api/clear-cache", methods=["POST"])
@require_auth
def clear_cache_endpoint():
    """
    Clear the backend data cache.
    Useful when the data seems outdated.
    """
    from services.data_service import clear_cache

    clear_cache()
    return jsonify(
        {
            "success": True,
            "message": "Cache limpo com sucesso",
            "timestamp": datetime.now().isoformat(),
        }
    )


@app.route("/api/debug/data-freshness/<symbol>")
@require_auth
def check_data_freshness(symbol: str):
    """
    Check the freshness of an asset's data.
    Useful for diagnosing outdated data problems.
    """
    symbol = symbol.upper()

    try:
        from services.data_service import get_stock_data, clear_cache

        # First, clear the cache to force a new fetch
        clear_cache()

        # Fetch fresh data
        data = get_stock_data(symbol)

        if not data:
            return (
                jsonify({"success": False, "error": f"Ação {symbol} não encontrada"}),
                404,
            )

        history = data.get("history", [])

        if not history:
            return jsonify({"success": False, "error": "Sem dados históricos"}), 400

        # Analyze the dates
        first_candle = history[0]
        last_candle = history[-1]

        # Convert timestamps
        from datetime import datetime as dt

        def parse_date(date_val):
            if isinstance(date_val, int):
                return dt.fromtimestamp(date_val)
            elif isinstance(date_val, str):
                try:
                    return dt.fromisoformat(date_val.replace("Z", "+00:00"))
                except Exception:
                    return date_val
            return date_val

        first_date = parse_date(first_candle.get("date"))
        last_date = parse_date(last_candle.get("date"))

        # Days since last update
        now = dt.now()
        if isinstance(last_date, dt):
            days_old = (now - last_date).days
        else:
            days_old = None

        return jsonify(
            sanitize_for_json(
                {
                    "success": True,
                    "data": {
                        "symbol": symbol,
                        "totalCandles": len(history),
                        "firstDate": str(first_date),
                        "lastDate": str(last_date),
                        "daysOld": days_old,
                        "isFresh": days_old is not None and days_old <= 1,
                        "dataSource": data.get("range", "unknown"),
                        "interval": data.get("interval", "1d"),
                        "isFractional": data.get("is_fractional", False),
                        "fractionalNote": data.get("fractional_note"),
                        "rawLastCandle": last_candle,
                    },
                    "checkedAt": now.isoformat(),
                }
            )
        )

    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================
# MACRO CONTEXT ENDPOINT
# ============================================


@app.route("/api/macro")
@require_auth
def get_macro_context():
    """Return macroeconomic data (IBOV, USD/BRL)."""
    try:
        from services.macro_service import get_macro_data

        macro = get_macro_data()
        if not macro:
            return (
                jsonify({"success": False, "error": "Dados macro indisponíveis"}),
                503,
            )
        return jsonify(
            {
                "success": True,
                "data": {
                    "ibov": {
                        "price": macro.ibov_price,
                        "change1d": macro.ibov_change_1d,
                        "change5d": macro.ibov_change_5d,
                        "change20d": macro.ibov_change_20d,
                        "regime": macro.ibov_regime,
                        "rsi": macro.ibov_rsi,
                    },
                    "usdBrl": {
                        "price": macro.usd_brl,
                        "change5d": macro.usd_change_5d,
                        "regime": macro.usd_regime,
                    },
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================
# RISK MANAGEMENT ENDPOINT
# ============================================


@app.route("/api/stock/<symbol>/position-sizing", methods=["POST"])
@require_auth
def calculate_position(symbol: str):
    """Calculate position sizing for a stock."""
    symbol = symbol.upper()
    try:
        from analysis.risk_management import calculate_position_sizing

        body = request.get_json() or {}
        capital = float(body.get("capital", 10000))

        # Fetch stock data to get stop/target
        data = get_stock_data(symbol)
        if not data:
            return (
                jsonify({"success": False, "error": f"Ação {symbol} não encontrada"}),
                404,
            )

        analysis = analyze_stock(symbol, data)
        if not analysis.get("valid"):
            return jsonify({"success": False, "error": "Análise inválida"}), 400

        result = calculate_position_sizing(
            capital=capital,
            entry_price=analysis.get("price", 0),
            stop_loss=analysis.get("stopLoss", 0),
            target1=analysis.get("target1", 0),
            score=analysis.get("score", 50),
            volatility=analysis.get("volatility", 0),
            atr=analysis.get("atr", 0),
        )

        return jsonify(
            {
                "success": True,
                "data": {
                    "ticker": symbol,
                    "entry_price": analysis.get("price"),
                    "stop_loss": analysis.get("stopLoss"),
                    "target1": analysis.get("target1"),
                    "score": analysis.get("score"),
                    **result,
                },
            }
        )
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================
# FEATURE FLAGS ENDPOINT
# ============================================


@app.route("/api/features")
@require_auth
def get_features():
    """Return features available to the user."""
    from core.features import get_user_features

    features = get_user_features()
    return jsonify({"success": True, "data": features.to_dict()})


# ============================================
# MULTI-TIMEFRAME CONFLUENCE ENDPOINT
# ============================================


@app.route("/api/stock/<symbol>/multi-timeframe")
@require_auth
def get_stock_multi_timeframe(symbol: str):
    """
    Analyze a stock across multiple timeframes (15m, 1h, 1d)
    and return confluence between them. PREMIUM only.
    """
    from core.features import feature_available, Feature

    if not feature_available(Feature.MULTI_TIMEFRAME):
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Multi-timeframe requer plano Premium",
                    "code": "FEATURE_LOCKED",
                }
            ),
            403,
        )

    symbol = symbol.upper()

    try:
        from analysis.multi_timeframe import calculate_mtf_confluence, TIMEFRAMES

        # Receive the timeframe selected by the user for relative labels
        selected_interval = request.args.get("interval", "1d")
        valid_intervals = ["15m", "1h", "1d"]
        if selected_interval not in valid_intervals:
            selected_interval = "1d"

        analyses = {}
        for tf in TIMEFRAMES:
            try:
                stock_data = get_stock_data(symbol, tf)
                if stock_data:
                    result = analyze_stock(
                        symbol, stock_data, include_advanced=True, interval=tf
                    )
                    if result.get("valid"):
                        analyses[tf] = result
            except Exception as e:
                print(f"Erro ao analisar {symbol} em {tf}: {e}")

        confluence = calculate_mtf_confluence(analyses, selected_interval=selected_interval)

        return jsonify(
            {
                "success": True,
                "data": {
                    "ticker": symbol,
                    **confluence,
                },
            }
        )

    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================
# BACKTESTING / ACCURACY ENDPOINTS
# ============================================


@app.route("/api/backtesting/accuracy")
@require_auth
def get_backtesting_accuracy():
    """Return accuracy statistics of the recommendations."""
    try:
        from analysis.backtesting import get_accuracy_stats

        stats = get_accuracy_stats(last_n=100)
        return jsonify({"success": True, "data": stats})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/backtesting/dashboard")
@require_auth
def get_backtesting_dashboard():
    """Return complete statistics for the performance dashboard."""
    try:
        from analysis.backtesting import get_dashboard_stats

        stats = get_dashboard_stats()
        return jsonify({"success": True, "data": stats})
    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/backtesting/history")
@require_auth
def get_backtesting_history():
    """Return recommendation history."""
    try:
        from analysis.backtesting import get_recent_recommendations

        ticker = request.args.get("ticker")
        limit = int(request.args.get("limit", 20))
        recs = get_recent_recommendations(ticker=ticker, limit=limit)
        return jsonify({"success": True, "data": recs})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/backtesting/verify", methods=["POST"])
@require_auth
def verify_backtesting_recommendations():
    """
    Check pending recommendations by fetching historical prices via yfinance.
    Fill return_5d/10d/20d with prices on the correct dates.
    """
    try:
        from analysis.backtesting import verify_pending_recommendations

        result = verify_pending_recommendations()
        return jsonify({"success": True, "data": result})
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================
# FUNDAMENTAL ANALYSIS ENDPOINTS
# ============================================


@app.route("/api/stock/<symbol>/fundamental")
@require_auth
def get_stock_fundamental(symbol: str):
    """
    Returns fundamental analysis for a stock.

    Uses Yahoo Finance quoteSummary API to fetch:
    - Valuation metrics (P/E, P/B, EV/EBITDA, PSR, DY)
    - Profitability metrics (ROE, ROA, Margins)
    - Debt metrics (Debt/Equity, Liquidity)
    - Growth metrics (Revenue Growth, Earnings Growth)

    Also calculates:
    - Category scores (0-100 each)
    - Total weighted score
    - Flags (QUALITY, UNDERVALUED, VALUE_TRAP, etc.)
    """
    symbol = symbol.upper()

    try:
        from services.fundamental_service import get_fundamental_data
        from analysis.fundamental_scoring import calculate_fundamental_score

        # Fetch fundamental data from Yahoo Finance
        fundamental_data = get_fundamental_data(symbol)

        if not fundamental_data:
            return (
                jsonify(
                    {
                        "success": False,
                        "error": f"Dados fundamentalistas não encontrados para {symbol}",
                        "code": "FUNDAMENTAL_NOT_FOUND",
                    }
                ),
                404,
            )

        # Calculate scores and detect flags
        scoring_result = calculate_fundamental_score(fundamental_data)

        # Prepare response
        data_dict = fundamental_data.to_dict()

        response_data = {
            "ticker": symbol,
            "name": data_dict.get("name", symbol),
            "sector": data_dict.get("sector"),
            "industry": data_dict.get("industry"),
            # Valuation
            "valuation": {
                "peRatio": data_dict.get("pe_ratio"),
                "forwardPe": data_dict.get("forward_pe"),
                "pbRatio": data_dict.get("pb_ratio"),
                "evEbitda": data_dict.get("ev_ebitda"),
                "psr": data_dict.get("psr"),
                "dividendYield": data_dict.get("dividend_yield"),
                "payoutRatio": data_dict.get("payout_ratio"),
            },
            # Profitability
            "profitability": {
                "roe": data_dict.get("roe"),
                "roa": data_dict.get("roa"),
                "profitMargin": data_dict.get("profit_margin"),
                "operatingMargin": data_dict.get("operating_margin"),
                "ebitdaMargin": data_dict.get("ebitda_margin"),
                "grossMargin": data_dict.get("gross_margin"),
            },
            # Debt
            "debt": {
                "debtToEquity": data_dict.get("debt_to_equity"),
                "totalDebt": data_dict.get("total_debt"),
                "totalCash": data_dict.get("total_cash"),
                "netDebt": data_dict.get("net_debt"),
                "currentRatio": data_dict.get("current_ratio"),
                "quickRatio": data_dict.get("quick_ratio"),
            },
            # Growth
            "growth": {
                "revenueGrowth": data_dict.get("revenue_growth"),
                "earningsGrowth": data_dict.get("earnings_growth"),
            },
            # Meta
            "meta": {
                "beta": data_dict.get("beta"),
                "employees": data_dict.get("employees"),
                "bookValue": data_dict.get("book_value"),
                "marketCap": data_dict.get("market_cap"),
            },
            # Scores
            "scores": scoring_result.get("scores", {}),
            # Flags
            "flags": scoring_result.get("flags", []),
            # Interpretation
            "interpretation": scoring_result.get("interpretation", "Neutro"),
        }

        return jsonify(
            sanitize_for_json(
                {
                    "success": True,
                    "data": response_data,
                    "analyzedAt": datetime.now().isoformat(),
                }
            )
        )

    except Exception as e:
        print(f"Erro em fundamental analysis: {e}")
        import traceback

        traceback.print_exc()
        return (
            jsonify({"success": False, "error": str(e), "code": "FUNDAMENTAL_ERROR"}),
            500,
        )


# ============================================
# SCANNER DE OPORTUNIDADES
# ============================================

from scanner.database import (
    get_active_opportunities_ranked,
    dismiss_opportunity as db_dismiss_opportunity,
    mark_clicked as db_mark_clicked,
    get_scanner_stats,
)


@app.route("/api/scanner/debug/<symbol>", methods=["GET"])
@require_auth
def scanner_debug(symbol):
    """Debug: show analysis context and detector results for a symbol."""
    try:
        from scanner.analyzer import analyze_for_opportunities, _build_analysis_context
        from scanner.opportunity_types import ALL_DETECTORS

        data = get_stock_data(symbol.upper(), "1d")
        if not data:
            return jsonify({"success": False, "error": f"No data for {symbol}"}), 404

        ctx = _build_analysis_context(symbol.upper(), data, "TIER_1")
        if not ctx:
            return jsonify({"success": False, "error": "Failed to build context"}), 500

        # Serialize context (remove non-serializable)
        safe_ctx = {}
        for k, v in ctx.items():
            if isinstance(v, (str, int, float, bool, type(None))):
                safe_ctx[k] = v
            elif isinstance(v, list):
                safe_ctx[k] = v[:5] if len(v) > 5 else v
            elif isinstance(v, dict):
                safe_ctx[k] = {sk: sv for sk, sv in v.items() if isinstance(sv, (str, int, float, bool, type(None)))}
            else:
                safe_ctx[k] = str(v)

        # Run each detector
        detector_results = {}
        for det in ALL_DETECTORS:
            try:
                result = det(ctx)
                detector_results[det.__name__] = {
                    "detected": bool(result),
                    "result": result if result else None,
                }
            except Exception as e:
                detector_results[det.__name__] = {"error": str(e)}

        return jsonify(sanitize_for_json({
            "success": True,
            "symbol": symbol.upper(),
            "context": safe_ctx,
            "detectors": detector_results,
        }))
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/scanner/opportunities", methods=["GET"])
@require_auth
def scanner_opportunities():
    """List active opportunities ranked by effective_score."""
    try:
        limit = request.args.get("limit", 20, type=int)
        opportunity_type = request.args.get("type")
        sector = request.args.get("sector")
        min_score = request.args.get("min_score", type=int)

        opportunities = get_active_opportunities_ranked(
            limit=limit,
            opportunity_type=opportunity_type,
            sector=sector,
            min_score=min_score,
        )

        return jsonify(sanitize_for_json({
            "success": True,
            "data": opportunities,
            "total": len(opportunities),
        }))
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/scanner/opportunities/<int:opp_id>/dismiss", methods=["POST"])
@require_auth
def scanner_dismiss(opp_id):
    """Dismiss (hide) an opportunity."""
    try:
        db_dismiss_opportunity(opp_id)
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/scanner/opportunities/<int:opp_id>/click", methods=["POST"])
@require_auth
def scanner_click(opp_id):
    """Record a click on an opportunity."""
    try:
        db_mark_clicked(opp_id)
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/scanner/stats", methods=["GET"])
@require_auth
def scanner_stats():
    """Scanner statistics."""
    try:
        stats = get_scanner_stats()
        from scanner.scheduler import get_scanner_status, start_scanner
        # Ensure scanner is running (auto-recovery)
        if not get_scanner_status()["scanner_running"]:
            start_scanner()
        stats.update(get_scanner_status())
        return jsonify(sanitize_for_json({"success": True, "data": stats}))
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


_last_trigger_time = 0

@app.route("/api/scanner/trigger", methods=["POST"])
@require_auth
def scanner_trigger():
    """Trigger a manual scan cycle (rate-limited: 1 per 5min)."""
    global _last_trigger_time
    import time as _time
    now = _time.time()
    if now - _last_trigger_time < 300:
        remaining = int(300 - (now - _last_trigger_time))
        return jsonify({
            "success": False,
            "error": f"Rate limit: aguarde {remaining}s antes do proximo trigger",
        }), 429

    _last_trigger_time = now

    import threading
    from scanner.engine import run_scan_cycle
    t = threading.Thread(target=run_scan_cycle, kwargs={"batch_delay": 3.0}, daemon=True)
    t.start()

    return jsonify({"success": True, "message": "Scan iniciado"})


@app.route("/api/scanner/performance", methods=["GET"])
@require_auth
def scanner_performance():
    """
    Cross scanner opportunities with backtesting results.
    Return accuracy_rate, avg_return per opportunity type.
    """
    try:
        import sqlite3 as _sqlite3

        scanner_db = os.path.join(os.path.dirname(__file__), "database", "scanner.db")
        bt_db = os.path.join(os.path.dirname(__file__), "database", "backtesting.db")

        # Get all scanner opportunities
        scanner_conn = _sqlite3.connect(scanner_db)
        scanner_conn.row_factory = _sqlite3.Row
        scanner_rows = scanner_conn.execute("""
            SELECT id, symbol, opportunity_type, score, detected_at
            FROM opportunities
            ORDER BY detected_at DESC
        """).fetchall()
        scanner_conn.close()
        scanner_opps = [dict(r) for r in scanner_rows]

        # Get backtesting recommendations linked to scanner
        bt_conn = _sqlite3.connect(bt_db)
        bt_conn.row_factory = _sqlite3.Row
        bt_rows = bt_conn.execute("""
            SELECT ticker, scanner_opportunity_id, recommendation, score,
                   return_5d, return_10d, return_20d, was_correct, timestamp
            FROM recommendations
            WHERE scanner_opportunity_id IS NOT NULL
        """).fetchall()
        bt_conn.close()
        bt_recs = [dict(r) for r in bt_rows]

        # Build lookup: scanner_opportunity_id -> backtesting result
        bt_by_opp_id = {}
        for rec in bt_recs:
            bt_by_opp_id[rec["scanner_opportunity_id"]] = rec

        # Aggregate by opportunity_type
        type_stats = {}
        total_opportunities = len(scanner_opps)
        total_with_result = 0

        for opp in scanner_opps:
            opp_type = opp["opportunity_type"]
            if opp_type not in type_stats:
                type_stats[opp_type] = {
                    "total": 0,
                    "with_result": 0,
                    "correct": 0,
                    "returns_5d": [],
                    "returns_20d": [],
                }

            type_stats[opp_type]["total"] += 1

            bt_rec = bt_by_opp_id.get(opp["id"])
            if bt_rec and bt_rec.get("return_5d") is not None:
                type_stats[opp_type]["with_result"] += 1
                total_with_result += 1
                if bt_rec.get("was_correct"):
                    type_stats[opp_type]["correct"] += 1
                if bt_rec.get("return_5d") is not None:
                    type_stats[opp_type]["returns_5d"].append(bt_rec["return_5d"])
                if bt_rec.get("return_20d") is not None:
                    type_stats[opp_type]["returns_20d"].append(bt_rec["return_20d"])

        by_type = []
        for opp_type, stats in type_stats.items():
            entry = {
                "opportunity_type": opp_type,
                "total": stats["total"],
                "with_result": stats["with_result"],
                "accuracy_rate": round(stats["correct"] / stats["with_result"] * 100, 1) if stats["with_result"] > 0 else None,
                "avg_return_5d": round(sum(stats["returns_5d"]) / len(stats["returns_5d"]), 2) if stats["returns_5d"] else None,
                "avg_return_20d": round(sum(stats["returns_20d"]) / len(stats["returns_20d"]), 2) if stats["returns_20d"] else None,
            }
            by_type.append(entry)

        by_type.sort(key=lambda x: x["total"], reverse=True)
        overall_correct = sum(s["correct"] for s in type_stats.values())

        return jsonify(sanitize_for_json({
            "success": True,
            "data": {
                "total_opportunities": total_opportunities,
                "total_with_result": total_with_result,
                "accuracy_rate": round(overall_correct / total_with_result * 100, 1) if total_with_result > 0 else None,
                "by_type": by_type,
            },
        }))
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================
# ENTRY POINT
# ============================================

if __name__ == "__main__":

    print(f"🚀 Starting API on port {config.port}...")
    print(f"📊 API v{config.version} - Professional Technical Analysis")
    print("📊 Implemented indicators:")
    print("   - Momentum: RSI, MFI, Stochastic")
    print("   - Trend: MACD, ADX, SMA, EMA")
    print("   - Volume: OBV, Volume Analysis")
    print("   - Volatility: ATR, Bollinger Bands")
    print("   - Levels: Fibonacci, Support/Resistance")
    print("   - Patterns: Candlesticks, Divergences")
    print("🎯 Expert Techniques:")
    print("   - Ichimoku Kinko Hyo (Goichi Hosoda)")
    print("   - Wyckoff Analysis (Richard Wyckoff)")
    print("   - Pivot Points (Standard, Fibonacci)")
    print("📊 Endpoints:")
    print("   - GET  /api/stocks-basic         (basic data)")
    print("   - POST /api/analyze-selected     (full analysis)")
    print("   - POST /api/ai-analysis-batch    (AI analysis)")
    print("   - GET  /api/stock/<SYMBOL>       (details)")
    print("   - GET  /api/ai-analysis/<SYMBOL> (individual AI)")
    print("📈 Simulator:")
    print("   - GET/POST /api/simulator/portfolios")
    print("   - GET/PUT/DELETE /api/simulator/portfolios/<id>")
    print("   - GET/POST /api/simulator/portfolios/<id>/trades")
    print("   - GET /api/simulator/portfolios/<id>/positions")
    print("   - GET /api/simulator/portfolios/<id>/summary")
    print("🔍 Scanner:")
    print("   - GET  /api/scanner/opportunities")
    print("   - POST /api/scanner/opportunities/<id>/dismiss")
    print("   - POST /api/scanner/opportunities/<id>/click")
    print("   - GET  /api/scanner/stats")

    app.run(host=config.host, port=config.port, debug=config.debug)
