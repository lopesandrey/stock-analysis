"""
Analysis module - Patterns, divergences, scoring, and signals.
"""

from .patterns import detect_candlestick_patterns
from .divergence import detect_divergence, detect_macd_divergence
from .scoring import calculate_score, ScoreResult
from .signals import generate_signals, SignalResult
from .wyckoff import (
    analyze_wyckoff,
    determine_wyckoff_phase,
    identify_trading_range,
    detect_spring,
    detect_upthrust,
    detect_sign_of_strength,
    detect_sign_of_weakness,
    calculate_wyckoff_score,
    WyckoffEvent,
    WyckoffPhase,
    TradingRange,
)

__all__ = [
    # Patterns
    "detect_candlestick_patterns",
    # Divergence
    "detect_divergence",
    "detect_macd_divergence",
    # Scoring
    "calculate_score",
    "ScoreResult",
    # Signals
    "generate_signals",
    "SignalResult",
    # Wyckoff Analysis (Richard Wyckoff)
    "analyze_wyckoff",
    "determine_wyckoff_phase",
    "identify_trading_range",
    "detect_spring",
    "detect_upthrust",
    "detect_sign_of_strength",
    "detect_sign_of_weakness",
    "calculate_wyckoff_score",
    "WyckoffEvent",
    "WyckoffPhase",
    "TradingRange",
]
