"""
Feature Flags - Modular control of premium features

Defines which features are available per user plan.
Each feature can be enabled/disabled independently.

Plans:
- FREE: Basic technical analysis (score, indicators, signals)
- PRO: + Advanced analysis, macro, historical patterns
- PREMIUM: + AI (Claude), multi-timeframe, alerts
"""

from typing import Dict, Set
from dataclasses import dataclass, field


# All available features
class Feature:
    # Basic (FREE)
    TECHNICAL_ANALYSIS = "technical_analysis"
    BASIC_INDICATORS = "basic_indicators"
    CANDLESTICK_PATTERNS = "candlestick_patterns"
    SCORE_BASIC = "score_basic"

    # Pro
    ADVANCED_SCORING = "advanced_scoring"
    CONFLUENCE_SIGNALS = "confluence_signals"
    COMPOSITE_SCORE = "composite_score"
    MACRO_CONTEXT = "macro_context"
    PATTERN_HISTORY = "pattern_history"
    FUNDAMENTAL_ANALYSIS = "fundamental_analysis"

    # Premium
    AI_ANALYSIS = "ai_analysis"
    AI_MEMORY = "ai_memory"
    MULTI_TIMEFRAME = "multi_timeframe"
    ALERTS = "alerts"


# Plan definitions
PLAN_FEATURES: Dict[str, Set[str]] = {
    "FREE": {
        Feature.TECHNICAL_ANALYSIS,
        Feature.BASIC_INDICATORS,
        Feature.CANDLESTICK_PATTERNS,
        Feature.SCORE_BASIC,
    },
    "PRO": {
        Feature.TECHNICAL_ANALYSIS,
        Feature.BASIC_INDICATORS,
        Feature.CANDLESTICK_PATTERNS,
        Feature.SCORE_BASIC,
        Feature.ADVANCED_SCORING,
        Feature.CONFLUENCE_SIGNALS,
        Feature.COMPOSITE_SCORE,
        Feature.MACRO_CONTEXT,
        Feature.PATTERN_HISTORY,
        Feature.FUNDAMENTAL_ANALYSIS,
    },
    "PREMIUM": {
        Feature.TECHNICAL_ANALYSIS,
        Feature.BASIC_INDICATORS,
        Feature.CANDLESTICK_PATTERNS,
        Feature.SCORE_BASIC,
        Feature.ADVANCED_SCORING,
        Feature.CONFLUENCE_SIGNALS,
        Feature.COMPOSITE_SCORE,
        Feature.MACRO_CONTEXT,
        Feature.PATTERN_HISTORY,
        Feature.FUNDAMENTAL_ANALYSIS,
        Feature.AI_ANALYSIS,
        Feature.AI_MEMORY,
        Feature.MULTI_TIMEFRAME,
        Feature.ALERTS,
    },
}


@dataclass
class UserFeatures:
    """Features available to a user."""
    plan: str = "PREMIUM"  # Default PREMIUM during development
    enabled_features: Set[str] = field(default_factory=set)

    def __post_init__(self):
        if not self.enabled_features:
            self.enabled_features = PLAN_FEATURES.get(self.plan, PLAN_FEATURES["FREE"])

    def has(self, feature: str) -> bool:
        """Check whether the feature is enabled."""
        return feature in self.enabled_features

    def to_dict(self) -> Dict:
        return {
            "plan": self.plan,
            "features": list(self.enabled_features),
        }


def get_user_features(user_id: int = None) -> UserFeatures:
    """
    Return the user's features.

    For now returns PREMIUM for everyone (development).
    In the future, queries the database for the user's plan.

    Args:
        user_id: User ID (optional, for future queries)

    Returns:
        UserFeatures with enabled features
    """
    # TODO: Query user plan from the database
    # For now, everyone has PREMIUM access
    return UserFeatures(plan="PREMIUM")


def feature_available(feature: str, user_id: int = None) -> bool:
    """
    Quickly check whether a feature is available.

    Args:
        feature: Feature name (use Feature.*)
        user_id: User ID

    Returns:
        True if available
    """
    return get_user_features(user_id).has(feature)
