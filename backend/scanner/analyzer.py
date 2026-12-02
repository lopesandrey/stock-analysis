"""
Scanner Analyzer - Analysis orchestrator for opportunity detection.

Reuses all existing functions from indicators/ and analysis/.
"""

import sys
import os
import traceback
import numpy as np
from typing import Dict, List

# Ensure backend is in path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.constants import STOCK_SECTORS
from core.timeframe_config import is_analysis_enabled, get_param_adjustment
from indicators.momentum import calculate_rsi, calculate_stochastic, calculate_mfi
from indicators.trend import calculate_sma, calculate_ema, calculate_macd, calculate_adx
from indicators.volatility import calculate_atr, calculate_bollinger, calculate_volatility
from indicators.volume import calculate_obv, calculate_volume_analysis
from indicators.levels import calculate_fibonacci_levels, find_support_resistance
from analysis.patterns import detect_candlestick_patterns
from analysis.divergence import detect_rsi_divergence, detect_obv_divergence
from analysis.market_structure import analyze_market_structure
from analysis.market_regime import analyze_market_regime
from analysis.volume_profile import analyze_volume_profile
from analysis.liquidity import analyze_liquidity
from analysis.fair_value_gap import analyze_fair_value_gaps
from analysis.confluence import analyze_confluence

from scanner.opportunity_types import ALL_DETECTORS
from scanner.database import update_type_performance
from scanner.validation import validate_opportunity_system


def analyze_for_opportunities(symbol: str, stock_data: Dict, tier: str) -> List[Dict]:
    """
    Analyze a symbol for all 10 opportunity archetypes.

    Args:
        symbol: Stock ticker
        stock_data: Raw stock data from get_stock_data
        tier: TIER_1, TIER_2, or TIER_3

    Returns:
        List of detected opportunities
    """
    try:
        ctx = _build_analysis_context(symbol, stock_data, tier)
        if not ctx:
            return []
    except Exception as e:
        print(f"  [Scanner] Error building context for {symbol}: {e}")
        return []

    opportunities = []
    for detector in ALL_DETECTORS:
        try:
            result = detector(ctx)
            if result and result.get("detected"):
                result["symbol"] = symbol
                result["name"] = stock_data.get("name", symbol)
                result["sector"] = STOCK_SECTORS.get(symbol, "")
                result["tier"] = tier
                result["price"] = float(ctx.get("price", 0))
                result["score"] = int(result.get("score", 50))
                result["confidence"] = float(result.get("confidence", 0.5))

                # System validation (Layer 1)
                validation = validate_opportunity_system(result, ctx)
                result.update(validation)

                opportunities.append(result)

                # Update performance counter
                update_type_performance(result["opportunity_type"], detected=1)
        except Exception as e:
            print(f"  [Scanner] Detector {detector.__name__} error for {symbol}: {e}")
            continue

    return opportunities


def _build_analysis_context(symbol: str, stock_data: Dict, tier: str) -> Dict:
    """Build full analysis context with all indicators and advanced analyses."""
    history = stock_data.get("history", [])
    if len(history) < 50:
        return {}

    # Extract arrays
    opens = np.array([h.get("open", h.get("close", 0)) for h in history])
    closes = np.array([h.get("close", 0) for h in history])
    highs = np.array([h.get("high", h.get("close", 0)) for h in history])
    lows = np.array([h.get("low", h.get("close", 0)) for h in history])
    volumes = np.array([h.get("volume", 0) for h in history])

    current_price = closes[-1]

    # ---- Basic Indicators ----
    sma20 = calculate_sma(closes, 20)
    sma50 = calculate_sma(closes, 50)
    rsi = calculate_rsi(closes, 14)
    macd_line, macd_signal, macd_histogram = calculate_macd(closes)
    adx, plus_di, minus_di = calculate_adx(highs, lows, closes, 14)
    obv, obv_trend, obv_divergence = calculate_obv(closes, volumes)
    volume_analysis = calculate_volume_analysis(volumes, closes)
    atr = calculate_atr(highs, lows, closes, 14)
    support_resistance = find_support_resistance(closes, highs, lows, 5, 3)
    rsi_div, _ = detect_rsi_divergence(closes, 14, 15)
    patterns = detect_candlestick_patterns(opens, highs, lows, closes)

    # Returns
    return_5d = (
        ((closes[-1] - closes[-5]) / closes[-5]) * 100
        if len(closes) >= 5
        else 0
    )

    # ---- Advanced Analyses ----
    structure_analysis = {}
    regime_analysis = {}
    volume_profile_analysis = {}
    fvg_analysis = {}
    wyckoff_analysis = {}

    try:
        structure_analysis = analyze_market_structure(highs, lows, closes, lookback=5) or {}
    except Exception:
        pass

    try:
        regime_analysis = analyze_market_regime(
            adx=adx, plus_di=plus_di, minus_di=minus_di,
            atr=atr, current_price=float(current_price),
            volatility=calculate_volatility(closes, 20),
            bb_width=0.05,
            closes=closes, highs=highs, lows=lows,
            structure_type=structure_analysis.get("structure_type", "RANGING"),
        ) or {}
    except Exception:
        pass

    try:
        volume_profile_analysis = analyze_volume_profile(closes, highs, lows, volumes, lookback=50) or {}
    except Exception:
        pass

    try:
        fvg_analysis = analyze_fair_value_gaps(opens, highs, lows, closes, lookback=50, min_gap_pct=0.3) or {}
    except Exception:
        pass

    try:
        if is_analysis_enabled("1d", "wyckoff"):
            wyckoff_volume_profile = None
            if volume_profile_analysis:
                wyckoff_volume_profile = {
                    "poc": volume_profile_analysis.get("poc", 0),
                    "vah": volume_profile_analysis.get("vah", 0),
                    "val": volume_profile_analysis.get("val", 0),
                }
            from analysis.wyckoff import analyze_wyckoff
            wyckoff_analysis = analyze_wyckoff(
                highs, lows, closes, volumes, lookback=50,
                volume_profile=wyckoff_volume_profile,
            ) or {}
    except Exception:
        pass

    # Confluence
    confluence_data = {}
    try:
        confluence_data = analyze_confluence(
            indicators={
                "rsi": rsi, "adx": adx, "plusDI": plus_di, "minusDI": minus_di,
                "macd": macd_line, "macdSignal": macd_signal, "macdHistogram": macd_histogram,
                "sma20": sma20, "sma50": sma50, "currentPrice": float(current_price),
                "volumeRatio": volume_analysis.get("volume_ratio", 1.0),
                "obvTrend": obv_trend,
            },
            structure_analysis=structure_analysis,
            regime_analysis=regime_analysis,
        ) or {}
    except Exception:
        pass

    # Build context dict for detectors
    ctx = {
        "symbol": symbol,
        "tier": tier,
        "price": float(current_price),
        "sma20": float(sma20),
        "sma50": float(sma50),
        "rsi": float(rsi),
        "macd": float(macd_line),
        "macd_signal": float(macd_signal),
        "macd_histogram": float(macd_histogram),
        "adx": float(adx),
        "plus_di": float(plus_di),
        "minus_di": float(minus_di),
        "obv_trend": obv_trend,
        "volume_ratio": volume_analysis.get("volume_ratio", 1.0),
        "volume_trend": volume_analysis.get("volume_trend", "NORMAL"),
        "accumulation": volume_analysis.get("accumulation", False),
        "distribution": volume_analysis.get("distribution", False),
        "volume_spike": volume_analysis.get("volume_spike", False),
        "atr": float(atr),
        "supports": support_resistance.get("supports", []),
        "resistances": support_resistance.get("resistances", []),
        "rsi_divergence": rsi_div,
        "patterns": patterns,
        "return_5d": float(return_5d),
        # Advanced
        "structure": structure_analysis,
        "regime": regime_analysis,
        "wyckoff": wyckoff_analysis,
        "fvgs": (fvg_analysis.get("bullish_fvgs", []) + fvg_analysis.get("bearish_fvgs", [])) if isinstance(fvg_analysis, dict) else [],
        "bullish_fvgs": fvg_analysis.get("bullish_fvgs", []) if isinstance(fvg_analysis, dict) else [],
        "bearish_fvgs": fvg_analysis.get("bearish_fvgs", []) if isinstance(fvg_analysis, dict) else [],
        "nearest_bullish_fvg": fvg_analysis.get("nearest_bullish") if isinstance(fvg_analysis, dict) else None,
        "poc": volume_profile_analysis.get("poc"),
        "vah": volume_profile_analysis.get("vah"),
        "val": volume_profile_analysis.get("val"),
        "confluence": confluence_data,
    }

    return ctx
