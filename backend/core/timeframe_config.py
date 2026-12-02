"""
Timeframe-specific indicator configuration.

Defines which indicators are enabled, disabled, or have modified
parameters based on the selected timeframe.

Some indicators/analyses don't make sense for certain timeframes:
- Ichimoku: Designed for daily charts (52 periods = 1 quarter)
- Wyckoff: Requires weeks/months of accumulation/distribution
- SMA 200: In 15min = only 2 days of data, meaningless

Others work better in certain timeframes:
- Pivot Points: Ideal for intraday (uses previous day's H/L/C)
- RSI/Stochastic: Work well in all timeframes
"""

from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class TimeframeConfig:
    """Configuration for a specific timeframe."""
    interval: str
    label: str
    disabled_analysis: List[str]
    warnings: List[str]
    param_adjustments: Dict[str, int]
    priority_indicators: List[str]


# Configuration per timeframe
TIMEFRAME_CONFIGS: Dict[str, TimeframeConfig] = {
    "15m": TimeframeConfig(
        interval="15m",
        label="15 Minutos",
        disabled_analysis=["ichimoku", "wyckoff"],
        warnings=[
            "⚠️ Ichimoku desabilitado - projetado para gráfico diário (52 períodos = 1 trimestre)",
            "⚠️ Wyckoff desabilitado - requer semanas/meses de acumulação/distribuição",
            "⚠️ MACD pode gerar mais falsos sinais em 15min",
            "⚠️ Market Structure menos confiável em intraday",
            "💡 Pivot Points são ideais para operações intraday",
        ],
        param_adjustments={
            "sma_long_period": 50,  # Instead of 200 (200 candles of 15min = only ~2 days)
        },
        priority_indicators=["pivots", "rsi", "stochastic", "bollinger", "vwap"]
    ),
    "1h": TimeframeConfig(
        interval="1h",
        label="1 Hora",
        disabled_analysis=["wyckoff"],
        warnings=[
            "⚠️ Wyckoff desabilitado - requer timeframe diário para identificar fases",
            "⚠️ Ichimoku: use com cautela em 1h - parâmetros originais são para diário",
            "💡 MACD e Pivot Points funcionam bem em 1h",
        ],
        param_adjustments={},
        priority_indicators=["pivots", "macd", "rsi", "ichimoku", "bollinger"]
    ),
    "1d": TimeframeConfig(
        interval="1d",
        label="Diário",
        disabled_analysis=[],
        warnings=[],
        param_adjustments={},
        priority_indicators=["wyckoff", "ichimoku", "market_structure", "macd", "volume_profile"]
    ),
}


def get_timeframe_config(interval: str) -> TimeframeConfig:
    """
    Get configuration for the specified timeframe.
    
    Args:
        interval: The timeframe interval ("15m", "1h", "1d")
    
    Returns:
        TimeframeConfig for the interval, defaults to "1d" if not found
    """
    return TIMEFRAME_CONFIGS.get(interval, TIMEFRAME_CONFIGS["1d"])


def is_analysis_enabled(interval: str, analysis_name: str) -> bool:
    """
    Check if a specific analysis is enabled for the timeframe.
    
    Args:
        interval: The timeframe interval
        analysis_name: Name of the analysis ("ichimoku", "wyckoff", etc.)
    
    Returns:
        True if enabled, False if disabled for this timeframe
    """
    config = get_timeframe_config(interval)
    return analysis_name.lower() not in [a.lower() for a in config.disabled_analysis]


def get_timeframe_warnings(interval: str) -> List[str]:
    """
    Get warnings for the specified timeframe.
    
    Args:
        interval: The timeframe interval
    
    Returns:
        List of warning messages for the user
    """
    config = get_timeframe_config(interval)
    return config.warnings


def get_param_adjustment(interval: str, param_name: str, default: int) -> int:
    """
    Get adjusted parameter value for the timeframe.
    
    Args:
        interval: The timeframe interval
        param_name: Name of the parameter to adjust
        default: Default value if no adjustment defined
    
    Returns:
        Adjusted parameter value
    """
    config = get_timeframe_config(interval)
    return config.param_adjustments.get(param_name, default)


def get_priority_indicators(interval: str) -> List[str]:
    """
    Get list of priority indicators for the timeframe.
    
    Args:
        interval: The timeframe interval
    
    Returns:
        List of indicator names that are most useful for this timeframe
    """
    config = get_timeframe_config(interval)
    return config.priority_indicators


def get_timeframe_info(interval: str) -> Dict:
    """
    Get complete timeframe information for API response.
    
    Args:
        interval: The timeframe interval
    
    Returns:
        Dict with all timeframe-related information
    """
    config = get_timeframe_config(interval)
    return {
        "interval": config.interval,
        "label": config.label,
        "disabled_analysis": config.disabled_analysis,
        "warnings": config.warnings,
        "priority_indicators": config.priority_indicators,
    }
