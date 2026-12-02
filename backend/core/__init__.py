"""
Core module - System settings and constants.
"""

from .config import Config, get_config
from .constants import IBOV_STOCKS, STOCK_SECTORS
from .timeframe_config import (
    TimeframeConfig,
    get_timeframe_config,
    is_analysis_enabled,
    get_timeframe_warnings,
    get_param_adjustment,
    get_priority_indicators,
    get_timeframe_info,
    TIMEFRAME_CONFIGS,
)

__all__ = [
    "Config",
    "get_config",
    "IBOV_STOCKS",
    "STOCK_SECTORS",
    # Timeframe configuration
    "TimeframeConfig",
    "get_timeframe_config",
    "is_analysis_enabled",
    "get_timeframe_warnings",
    "get_param_adjustment",
    "get_priority_indicators",
    "get_timeframe_info",
    "TIMEFRAME_CONFIGS",
]
