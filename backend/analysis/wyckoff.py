"""
Wyckoff Analysis - Institutional Methodology (Enhanced v2.0)

Developed by Richard D. Wyckoff (1873-1934), legendary trader and educator.
Based on 40 years of observing the "Composite Man" (Smart Money) behavior.

Cycle Phases:
1. ACCUMULATION - Smart Money buying (PS, SC, AR, ST, Spring, SOS)
2. MARKUP - Uptrend
3. DISTRIBUTION - Smart Money selling (PSY, BC, AR, ST, UT, SOW)
4. MARKDOWN - Downtrend

Key Events:
- Spring: False breakout downward followed by reversal (buy signal)
- Upthrust: False breakout upward followed by reversal (sell signal)
- SOS (Sign of Strength): Range breakout with volume
- SOW (Sign of Weakness): Range breakdown with volume

Enhancements v2.0:
- ATR-based adaptive tolerance for range detection
- Volume Profile integration (POC/VAH/VAL validation)
- MM200 trend filter for phase classification
- Improved strength calculation for Spring/Upthrust
"""

import numpy as np
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class WyckoffEvent:
    """Represents a detected Wyckoff event."""
    event_type: str  # SPRING, UPTHRUST, SOS, SOW, TEST, LPS, LPSY
    price: float
    candle_index: int
    volume_confirmation: bool
    strength: str  # STRONG, MEDIUM, WEAK
    strength_score: float = 0.0  # 0-100 for more granular strength


@dataclass
class TradingRange:
    """Represents an identified trading range."""
    high: float
    low: float
    is_valid: bool
    duration_bars: int
    touches_high: int
    touches_low: int
    volume_validated: bool = False  # True if validated by Volume Profile
    atr_tolerance: float = 0.0  # ATR-based tolerance used


@dataclass
class WyckoffPhase:
    """Represents the current Wyckoff cycle phase."""
    phase: str  # ACCUMULATION, MARKUP, DISTRIBUTION, MARKDOWN, RANGING
    confidence: float
    events: List[WyckoffEvent]
    trading_range: Optional[TradingRange]
    trend_aligned: bool = True  # True if phase aligns with major trend (MM200)


def calculate_atr(highs: np.ndarray, lows: np.ndarray, closes: np.ndarray,
                  period: int = 14) -> float:
    """
    Calculate ATR (Average True Range) for adaptive tolerance.
    
    Args:
        highs: Array of highs
        lows: Array of lows
        closes: Array of closes
        period: ATR period (default: 14)
    
    Returns:
        ATR value
    """
    if len(closes) < period + 1:
        return float(np.mean(highs - lows)) if len(highs) > 0 else 1.0
    
    tr_list = []
    for i in range(1, len(closes)):
        tr = max(
            highs[i] - lows[i],
            abs(highs[i] - closes[i-1]),
            abs(lows[i] - closes[i-1])
        )
        tr_list.append(tr)
    
    if len(tr_list) < period:
        return float(np.mean(tr_list)) if tr_list else 1.0
    
    # Wilder's smoothing
    atr = np.mean(tr_list[:period])
    for i in range(period, len(tr_list)):
        atr = (atr * (period - 1) + tr_list[i]) / period
    
    return float(atr)


def calculate_adaptive_tolerance(highs: np.ndarray, lows: np.ndarray,
                                  closes: np.ndarray, base_tolerance: float = 0.02) -> float:
    """
    Calculate ATR-based adaptive tolerance for range detection.
    
    More volatile assets get wider tolerance, less volatile get tighter.
    This prevents false range detection in volatile stocks.
    
    Args:
        highs: Array of highs
        lows: Array of lows
        closes: Array of closes
        base_tolerance: Base tolerance percentage (default: 2%)
    
    Returns:
        Adjusted tolerance as decimal (e.g., 0.025 = 2.5%)
    """
    if len(closes) < 15:
        return base_tolerance
    
    atr = calculate_atr(highs, lows, closes, period=14)
    current_price = closes[-1]
    
    if current_price <= 0:
        return base_tolerance
    
    # ATR as percentage of price
    atr_pct = atr / current_price
    
    # Adaptive tolerance: scale between 1.5% and 4% based on volatility
    # Low volatility (<1% ATR): use ~1.5%
    # High volatility (>3% ATR): use ~4%
    min_tolerance = 0.015
    max_tolerance = 0.04
    
    # Linear scaling: normalize ATR% to 0-1 range (assuming 0.5% to 3.5% range)
    normalized_atr = max(0, min(1, (atr_pct - 0.005) / 0.03))
    
    adaptive_tolerance = min_tolerance + (max_tolerance - min_tolerance) * normalized_atr
    
    return adaptive_tolerance


def identify_trading_range(highs: np.ndarray, lows: np.ndarray,
                            closes: np.ndarray,
                            lookback: int = 50,
                            tolerance_pct: float = 0.02,
                            use_adaptive_tolerance: bool = True) -> TradingRange:
    """
    Identify if the asset is in a trading range.
    
    Enhanced v2.0: Uses ATR-based adaptive tolerance.
    
    A trading range is characterized by:
    - Multiple touches at resistance and support
    - Price oscillating between defined levels
    - Generally lower volume within the range
    
    Args:
        highs: Array of highs
        lows: Array of lows
        closes: Array of closes
        lookback: Analysis period
        tolerance_pct: Base tolerance to consider equal touches
        use_adaptive_tolerance: If True, adjusts tolerance based on ATR
    
    Returns:
        TradingRange with range information
    """
    if len(highs) < lookback:
        return TradingRange(
            high=0, low=0, is_valid=False,
            duration_bars=0, touches_high=0, touches_low=0
        )
    
    # Use recent period
    highs_subset = highs[-lookback:]
    lows_subset = lows[-lookback:]
    closes_subset = closes[-lookback:]
    
    # Calculate adaptive tolerance if enabled
    if use_adaptive_tolerance:
        actual_tolerance_pct = calculate_adaptive_tolerance(highs, lows, closes, tolerance_pct)
    else:
        actual_tolerance_pct = tolerance_pct
    
    # Identify approximate range
    range_high = float(np.max(highs_subset))
    range_low = float(np.min(lows_subset))
    range_size = range_high - range_low
    
    if range_size <= 0:
        return TradingRange(
            high=range_high, low=range_low, is_valid=False,
            duration_bars=lookback, touches_high=0, touches_low=0,
            atr_tolerance=actual_tolerance_pct
        )
    
    # Count touches at resistance and support using adaptive tolerance
    tolerance = range_size * actual_tolerance_pct
    touches_high = 0
    touches_low = 0
    
    for i in range(len(highs_subset)):
        if highs_subset[i] >= range_high - tolerance:
            touches_high += 1
        if lows_subset[i] <= range_low + tolerance:
            touches_low += 1
    
    # Range is valid if it has at least 2 touches at each extreme
    is_valid = touches_high >= 2 and touches_low >= 2
    
    # Also check if price is contained within the range
    price_range_pct = (range_high - range_low) / ((range_high + range_low) / 2) * 100
    
    # Range too large (>15%) is probably a trend, not accumulation
    # But for very volatile assets (high ATR), allow up to 18%
    max_range_pct = 15 + (actual_tolerance_pct - 0.02) * 100  # Slight adjustment
    if price_range_pct > max_range_pct:
        is_valid = False
    
    return TradingRange(
        high=round(range_high, 2),
        low=round(range_low, 2),
        is_valid=is_valid,
        duration_bars=lookback,
        touches_high=touches_high,
        touches_low=touches_low,
        atr_tolerance=round(actual_tolerance_pct, 4)
    )


def validate_range_with_volume_profile(trading_range: TradingRange,
                                        poc: float, vah: float, val: float) -> TradingRange:
    """
    Validate trading range using Volume Profile data.
    
    A valid Wyckoff accumulation/distribution range should:
    - Have POC near the middle of the range (institutions accumulating)
    - VAH/VAL should be close to range high/low
    
    Args:
        trading_range: The identified trading range
        poc: Point of Control price
        vah: Value Area High
        val: Value Area Low
    
    Returns:
        Updated TradingRange with volume_validated flag
    """
    if not trading_range.is_valid or poc == 0:
        return trading_range
    
    range_mid = (trading_range.high + trading_range.low) / 2
    range_size = trading_range.high - trading_range.low
    
    if range_size <= 0:
        return trading_range
    
    # Check if POC is within the range
    poc_in_range = trading_range.low <= poc <= trading_range.high
    
    # Check POC position (ideally in middle 60% of range for accumulation)
    poc_distance_from_mid = abs(poc - range_mid) / range_size
    poc_centered = poc_distance_from_mid < 0.3  # Within 30% of middle
    
    # Check if Value Area covers significant portion of the range
    value_area_size = vah - val
    value_area_coverage = value_area_size / range_size if range_size > 0 else 0
    good_coverage = value_area_coverage > 0.5  # VA covers >50% of range
    
    # Volume validated if POC is in range and reasonably centered
    volume_validated = poc_in_range and (poc_centered or good_coverage)
    
    return TradingRange(
        high=trading_range.high,
        low=trading_range.low,
        is_valid=trading_range.is_valid,
        duration_bars=trading_range.duration_bars,
        touches_high=trading_range.touches_high,
        touches_low=trading_range.touches_low,
        volume_validated=volume_validated,
        atr_tolerance=trading_range.atr_tolerance
    )


def calculate_spring_strength(candle_low: float, candle_close: float, candle_high: float,
                               range_low: float, range_high: float,
                               volume_ratio: float, following_performance: float) -> tuple:
    """
    Calculate comprehensive strength score for Spring event (0-100).
    
    Factors considered:
    1. Penetration depth (how far below range low)
    2. Recovery quality (how far above range low it closed)
    3. Volume signature
    4. Follow-through confirmation
    
    Args:
        candle_low: Low of the spring candle
        candle_close: Close of the spring candle
        candle_high: High of the spring candle
        range_low: Range low
        range_high: Range high
        volume_ratio: Volume vs average ratio
        following_performance: % of following candles that are higher
    
    Returns:
        Tuple of (strength_label, strength_score)
    """
    score = 0.0
    range_size = range_high - range_low
    
    if range_size <= 0:
        return "WEAK", 25.0
    
    # 1. Penetration score (0-25): Slight penetration is ideal, too deep is bad
    penetration = (range_low - candle_low) / range_size
    if 0.01 <= penetration <= 0.05:
        score += 25  # Ideal: 1-5% penetration
    elif 0.005 <= penetration <= 0.10:
        score += 15  # Acceptable
    elif penetration > 0.10:
        score += 5   # Too deep, might be real breakdown
    else:
        score += 10  # Very shallow
    
    # 2. Recovery score (0-25): Close should be above range low
    recovery = (candle_close - range_low) / range_size
    if recovery > 0.1:
        score += 25  # Strong recovery
    elif recovery > 0.02:
        score += 18
    elif recovery >= 0:
        score += 10  # Barely recovered
    else:
        score += 0   # Closed below range
    
    # 3. Volume score (0-25)
    if 1.5 <= volume_ratio <= 2.5:
        score += 25  # Ideal volume spike
    elif volume_ratio > 2.5:
        score += 20  # High volume (could be climax)
    elif 1.2 <= volume_ratio < 1.5:
        score += 15  # Moderate volume
    elif volume_ratio < 0.8:
        score += 18  # Low volume = "test" spring (also valid)
    else:
        score += 10
    
    # 4. Follow-through score (0-25)
    score += following_performance * 25
    
    # Determine label
    if score >= 75:
        strength = "STRONG"
    elif score >= 50:
        strength = "MEDIUM"
    else:
        strength = "WEAK"
    
    return strength, round(score, 1)


def detect_spring(highs: np.ndarray, lows: np.ndarray, closes: np.ndarray,
                   volumes: np.ndarray, trading_range: TradingRange,
                   lookback: int = 10) -> Optional[WyckoffEvent]:
    """
    Detect Spring - false breakout downward followed by reversal.
    
    Enhanced v2.0: Improved strength calculation with multiple factors.
    
    Criteria for Spring:
    1. Price breaks below the range low
    2. Volume analysis (high = climax spring, low = test)
    3. Close returns inside the range
    4. Following candles confirm upward reversal
    
    Args:
        highs: Array of highs
        lows: Array of lows
        closes: Array of closes
        volumes: Array of volumes
        trading_range: Identified range
        lookback: Candles to analyze
    
    Returns:
        WyckoffEvent if Spring detected, None otherwise
    """
    if not trading_range.is_valid or len(closes) < lookback:
        return None
    
    range_low = trading_range.low
    range_high = trading_range.high
    avg_volume = float(np.mean(volumes[-30:-lookback])) if len(volumes) > 30 else float(np.mean(volumes))
    
    best_spring = None
    best_score = 0
    
    for i in range(-lookback, -1):
        candle_low = lows[i]
        candle_close = closes[i]
        candle_high = highs[i]
        candle_volume = volumes[i]
        
        # Condition 1: Low broke below the range
        if candle_low < range_low:
            # Condition 2: Close returned above or near the range low
            if candle_close >= range_low * 0.99:  # 1% tolerance
                # Condition 3: Following candles confirm reversal
                following_closes = closes[i+1:] if i < -1 else []
                if len(following_closes) > 0:
                    # Calculate following performance
                    higher_closes = sum(1 for c in following_closes if c > candle_close)
                    following_performance = higher_closes / len(following_closes)
                    
                    if following_performance >= 0.5:
                        volume_ratio = candle_volume / avg_volume if avg_volume > 0 else 1
                        
                        # Calculate comprehensive strength
                        strength, strength_score = calculate_spring_strength(
                            candle_low, candle_close, candle_high,
                            range_low, range_high,
                            volume_ratio, following_performance
                        )
                        
                        volume_confirmation = volume_ratio > 1.3
                        
                        # Keep the strongest spring
                        if strength_score > best_score:
                            best_score = strength_score
                            best_spring = WyckoffEvent(
                                event_type="SPRING",
                                price=round(float(candle_low), 2),
                                candle_index=len(closes) + i,
                                volume_confirmation=volume_confirmation,
                                strength=strength,
                                strength_score=strength_score
                            )
    
    return best_spring


def calculate_upthrust_strength(candle_high: float, candle_close: float, candle_low: float,
                                 range_low: float, range_high: float,
                                 volume_ratio: float, following_performance: float) -> tuple:
    """
    Calculate comprehensive strength score for Upthrust event (0-100).
    
    Factors considered:
    1. Penetration height (how far above range high)
    2. Rejection quality (how far below range high it closed)
    3. Volume signature
    4. Follow-through confirmation
    
    Args:
        candle_high: High of the upthrust candle
        candle_close: Close of the upthrust candle
        candle_low: Low of the upthrust candle
        range_low: Range low
        range_high: Range high
        volume_ratio: Volume vs average ratio
        following_performance: % of following candles that are lower
    
    Returns:
        Tuple of (strength_label, strength_score)
    """
    score = 0.0
    range_size = range_high - range_low
    
    if range_size <= 0:
        return "WEAK", 25.0
    
    # 1. Penetration score (0-25): Slight penetration is ideal
    penetration = (candle_high - range_high) / range_size
    if 0.01 <= penetration <= 0.05:
        score += 25
    elif 0.005 <= penetration <= 0.10:
        score += 15
    elif penetration > 0.10:
        score += 5
    else:
        score += 10
    
    # 2. Rejection score (0-25): Close should be below range high
    rejection = (range_high - candle_close) / range_size
    if rejection > 0.1:
        score += 25
    elif rejection > 0.02:
        score += 18
    elif rejection >= 0:
        score += 10
    else:
        score += 0
    
    # 3. Volume score (0-25)
    if 1.5 <= volume_ratio <= 2.5:
        score += 25
    elif volume_ratio > 2.5:
        score += 20
    elif 1.2 <= volume_ratio < 1.5:
        score += 15
    else:
        score += 10
    
    # 4. Follow-through score (0-25)
    score += following_performance * 25
    
    if score >= 75:
        strength = "STRONG"
    elif score >= 50:
        strength = "MEDIUM"
    else:
        strength = "WEAK"
    
    return strength, round(score, 1)


def detect_upthrust(highs: np.ndarray, lows: np.ndarray, closes: np.ndarray,
                     volumes: np.ndarray, trading_range: TradingRange,
                     lookback: int = 10) -> Optional[WyckoffEvent]:
    """
    Detect Upthrust (UT) - false breakout upward followed by reversal.
    
    Enhanced v2.0: Improved strength calculation with multiple factors.
    
    Criteria for Upthrust:
    1. Price breaks above the range high
    2. High volume on breakout
    3. Close returns inside the range
    4. Following candles confirm downward reversal
    
    Args:
        highs: Array of highs
        lows: Array of lows
        closes: Array of closes
        volumes: Array of volumes
        trading_range: Identified range
        lookback: Candles to analyze
    
    Returns:
        WyckoffEvent if Upthrust detected, None otherwise
    """
    if not trading_range.is_valid or len(closes) < lookback:
        return None
    
    range_low = trading_range.low
    range_high = trading_range.high
    avg_volume = float(np.mean(volumes[-30:-lookback])) if len(volumes) > 30 else float(np.mean(volumes))
    
    best_upthrust = None
    best_score = 0
    
    for i in range(-lookback, -1):
        candle_high = highs[i]
        candle_close = closes[i]
        candle_low = lows[i]
        candle_volume = volumes[i]
        
        # Condition 1: High broke above the range
        if candle_high > range_high:
            # Condition 2: Close returned below or near the range high
            if candle_close <= range_high * 1.01:
                # Condition 3: Following candles confirm reversal
                following_closes = closes[i+1:] if i < -1 else []
                if len(following_closes) > 0:
                    lower_closes = sum(1 for c in following_closes if c < candle_close)
                    following_performance = lower_closes / len(following_closes)
                    
                    if following_performance >= 0.5:
                        volume_ratio = candle_volume / avg_volume if avg_volume > 0 else 1
                        
                        strength, strength_score = calculate_upthrust_strength(
                            candle_high, candle_close, candle_low,
                            range_low, range_high,
                            volume_ratio, following_performance
                        )
                        
                        volume_confirmation = volume_ratio > 1.3
                        
                        if strength_score > best_score:
                            best_score = strength_score
                            best_upthrust = WyckoffEvent(
                                event_type="UPTHRUST",
                                price=round(float(candle_high), 2),
                                candle_index=len(closes) + i,
                                volume_confirmation=volume_confirmation,
                                strength=strength,
                                strength_score=strength_score
                            )
    
    return best_upthrust


def detect_sign_of_strength(highs: np.ndarray, closes: np.ndarray,
                             volumes: np.ndarray, trading_range: TradingRange,
                             lookback: int = 5) -> Optional[WyckoffEvent]:
    """
    Detect Sign of Strength (SOS) - genuine breakout above the range.
    
    Criteria:
    1. Close above the range high
    2. Volume much above average
    3. Strong candle body (close near the high)
    
    Args:
        highs: Array of highs
        closes: Array of closes
        volumes: Array of volumes
        trading_range: Identified range
        lookback: Candles to analyze
    
    Returns:
        WyckoffEvent if SOS detected, None otherwise
    """
    if not trading_range.is_valid or len(closes) < lookback:
        return None
    
    range_high = trading_range.high
    avg_volume = float(np.mean(volumes[-30:-lookback])) if len(volumes) > 30 else float(np.mean(volumes))
    
    for i in range(-lookback, 0):
        candle_close = closes[i]
        candle_high = highs[i]
        candle_volume = volumes[i]
        
        # Close above range with strength
        if candle_close > range_high:
            # Close near the high (strong body)
            if candle_high > 0 and candle_close >= candle_high * 0.97:
                volume_ratio = candle_volume / avg_volume if avg_volume > 0 else 1
                
                # Volume must be significantly higher
                if volume_ratio > 1.5:
                    if volume_ratio > 2.5:
                        strength = "STRONG"
                    elif volume_ratio > 1.8:
                        strength = "MEDIUM"
                    else:
                        strength = "WEAK"
                    
                    return WyckoffEvent(
                        event_type="SOS",
                        price=round(float(candle_close), 2),
                        candle_index=len(closes) + i,
                        volume_confirmation=True,
                        strength=strength
                    )
    
    return None


def detect_sign_of_weakness(lows: np.ndarray, closes: np.ndarray,
                             volumes: np.ndarray, trading_range: TradingRange,
                             lookback: int = 5) -> Optional[WyckoffEvent]:
    """
    Detect Sign of Weakness (SOW) - genuine breakdown below the range.
    
    Criteria:
    1. Close below the range low
    2. Volume much above average
    3. Strong candle body (close near the low)
    
    Args:
        lows: Array of lows
        closes: Array of closes
        volumes: Array of volumes
        trading_range: Identified range
        lookback: Candles to analyze
    
    Returns:
        WyckoffEvent if SOW detected, None otherwise
    """
    if not trading_range.is_valid or len(closes) < lookback:
        return None
    
    range_low = trading_range.low
    avg_volume = float(np.mean(volumes[-30:-lookback])) if len(volumes) > 30 else float(np.mean(volumes))
    
    for i in range(-lookback, 0):
        candle_close = closes[i]
        candle_low = lows[i]
        candle_volume = volumes[i]
        
        # Close below range with strength
        if candle_close < range_low:
            # Close near the low (strong body)
            if candle_low > 0 and candle_close <= candle_low * 1.03:
                volume_ratio = candle_volume / avg_volume if avg_volume > 0 else 1
                
                if volume_ratio > 1.5:
                    if volume_ratio > 2.5:
                        strength = "STRONG"
                    elif volume_ratio > 1.8:
                        strength = "MEDIUM"
                    else:
                        strength = "WEAK"
                    
                    return WyckoffEvent(
                        event_type="SOW",
                        price=round(float(candle_close), 2),
                        candle_index=len(closes) + i,
                        volume_confirmation=True,
                        strength=strength
                    )
    
    return None


def analyze_volume_character(volumes: np.ndarray, closes: np.ndarray,
                              lookback: int = 20) -> Dict:
    """
    Analyze volume "character" according to Wyckoff.
    
    - Volume expanding on rallies = accumulation (bullish)
    - Volume expanding on declines = distribution (bearish)
    - Volume contracting = indecision
    
    Args:
        volumes: Array of volumes
        closes: Array of closes
        lookback: Analysis period
    
    Returns:
        Dict with volume analysis
    """
    if len(volumes) < lookback:
        return {
            "on_rallies": "UNKNOWN",
            "on_declines": "UNKNOWN",
            "interpretation": "Insufficient data"
        }
    
    volumes_subset = volumes[-lookback:]
    closes_subset = closes[-lookback:]
    
    # Separate up and down days
    up_volumes = []
    down_volumes = []
    
    for i in range(1, len(closes_subset)):
        if closes_subset[i] > closes_subset[i-1]:
            up_volumes.append(volumes_subset[i])
        elif closes_subset[i] < closes_subset[i-1]:
            down_volumes.append(volumes_subset[i])
    
    avg_up_volume = np.mean(up_volumes) if up_volumes else 0
    avg_down_volume = np.mean(down_volumes) if down_volumes else 0
    overall_avg = np.mean(volumes_subset)
    
    # Determine volume character
    if overall_avg > 0:
        up_ratio = avg_up_volume / overall_avg
        down_ratio = avg_down_volume / overall_avg
    else:
        up_ratio = 1
        down_ratio = 1
    
    on_rallies = "EXPANDING" if up_ratio > 1.1 else "CONTRACTING" if up_ratio < 0.9 else "NEUTRAL"
    on_declines = "EXPANDING" if down_ratio > 1.1 else "CONTRACTING" if down_ratio < 0.9 else "NEUTRAL"
    
    # Interpretation
    if on_rallies == "EXPANDING" and on_declines == "CONTRACTING":
        interpretation = "Accumulation - Smart Money buying on rallies"
    elif on_rallies == "CONTRACTING" and on_declines == "EXPANDING":
        interpretation = "Distribution - Smart Money selling on declines"
    elif on_rallies == "EXPANDING" and on_declines == "EXPANDING":
        interpretation = "High volatility - Battle between buyers and sellers"
    else:
        interpretation = "Indecision - No clear volume pattern"
    
    return {
        "on_rallies": on_rallies,
        "on_declines": on_declines,
        "avg_up_volume": round(avg_up_volume, 0),
        "avg_down_volume": round(avg_down_volume, 0),
        "interpretation": interpretation
    }


def calculate_mm200(closes: np.ndarray) -> Optional[float]:
    """
    Calculate 200-period Simple Moving Average.
    
    Args:
        closes: Array of closing prices
    
    Returns:
        MM200 value or None if insufficient data
    """
    if len(closes) < 200:
        return None
    return float(np.mean(closes[-200:]))


def get_trend_direction(current_price: float, mm200: Optional[float]) -> str:
    """
    Determine major trend direction based on MM200.
    
    Args:
        current_price: Current price
        mm200: 200-period moving average
    
    Returns:
        "BULLISH", "BEARISH", or "NEUTRAL"
    """
    if mm200 is None:
        return "NEUTRAL"
    
    # Calculate distance from MM200
    distance_pct = (current_price - mm200) / mm200 * 100
    
    if distance_pct > 3:
        return "BULLISH"
    elif distance_pct < -3:
        return "BEARISH"
    else:
        return "NEUTRAL"


def determine_wyckoff_phase(highs: np.ndarray, lows: np.ndarray,
                             closes: np.ndarray, volumes: np.ndarray,
                             lookback: int = 50,
                             mm200: Optional[float] = None,
                             poc: Optional[float] = None,
                             vah: Optional[float] = None,
                             val: Optional[float] = None) -> WyckoffPhase:
    """
    Determine the current Wyckoff cycle phase.
    
    Enhanced v2.0:
    - Integrates MM200 trend filter
    - Validates range with Volume Profile
    - Penalizes confidence for trend-misaligned phases
    
    Args:
        highs: Array of highs
        lows: Array of lows
        closes: Array of closes
        volumes: Array of volumes
        lookback: Analysis period
        mm200: 200-period moving average (optional, for trend filter)
        poc: Point of Control from Volume Profile (optional)
        vah: Value Area High from Volume Profile (optional)
        val: Value Area Low from Volume Profile (optional)
    
    Returns:
        WyckoffPhase with current phase and detected events
    """
    events: List[WyckoffEvent] = []
    current_price = closes[-1]
    
    # Identify trading range with adaptive tolerance
    trading_range = identify_trading_range(highs, lows, closes, lookback)
    
    # Validate range with Volume Profile if available
    if poc is not None and vah is not None and val is not None:
        trading_range = validate_range_with_volume_profile(trading_range, poc, vah, val)
    
    # Detect events
    spring = detect_spring(highs, lows, closes, volumes, trading_range)
    if spring:
        events.append(spring)
    
    upthrust = detect_upthrust(highs, lows, closes, volumes, trading_range)
    if upthrust:
        events.append(upthrust)
    
    sos = detect_sign_of_strength(highs, closes, volumes, trading_range)
    if sos:
        events.append(sos)
    
    sow = detect_sign_of_weakness(lows, closes, volumes, trading_range)
    if sow:
        events.append(sow)
    
    # Analyze volume
    volume_char = analyze_volume_character(volumes, closes)
    
    # Determine major trend from MM200
    major_trend = get_trend_direction(current_price, mm200)
    
    # Determine phase based on events and volume
    phase = "RANGING"
    confidence = 50.0
    trend_aligned = True
    
    if not trading_range.is_valid:
        # Not in range - determine trend
        price_change = (closes[-1] - closes[-min(lookback, len(closes)-1)]) / closes[-min(lookback, len(closes)-1)] * 100
        
        if price_change > 5:
            phase = "MARKUP"
            confidence = min(90, 50 + abs(price_change) * 2)
        elif price_change < -5:
            phase = "MARKDOWN"
            confidence = min(90, 50 + abs(price_change) * 2)
    else:
        # In range - determine type
        has_spring = any(e.event_type == "SPRING" for e in events)
        has_upthrust = any(e.event_type == "UPTHRUST" for e in events)
        has_sos = any(e.event_type == "SOS" for e in events)
        has_sow = any(e.event_type == "SOW" for e in events)
        
        bullish_volume = volume_char["on_rallies"] == "EXPANDING" and volume_char["on_declines"] == "CONTRACTING"
        bearish_volume = volume_char["on_rallies"] == "CONTRACTING" and volume_char["on_declines"] == "EXPANDING"
        
        if has_spring or has_sos:
            phase = "ACCUMULATION"
            confidence = 75.0
            if has_spring and bullish_volume:
                confidence = 90.0
            elif has_sos:
                phase = "MARKUP"  # Exiting accumulation
                confidence = 80.0
        
        elif has_upthrust or has_sow:
            phase = "DISTRIBUTION"
            confidence = 75.0
            if has_upthrust and bearish_volume:
                confidence = 90.0
            elif has_sow:
                phase = "MARKDOWN"  # Exiting distribution
                confidence = 80.0
        
        elif bullish_volume:
            phase = "ACCUMULATION"
            confidence = 60.0
        
        elif bearish_volume:
            phase = "DISTRIBUTION"
            confidence = 60.0
    
    # === MM200 TREND FILTER ===
    # Penalize phases that contradict major trend
    if mm200 is not None:
        if phase == "ACCUMULATION" and major_trend == "BEARISH":
            # Accumulation in bearish major trend is less reliable
            # Could be "re-distribution" instead
            confidence *= 0.7  # 30% penalty
            trend_aligned = False
        
        elif phase == "DISTRIBUTION" and major_trend == "BULLISH":
            # Distribution in bullish major trend is less reliable
            # Could be "re-accumulation" instead
            confidence *= 0.7
            trend_aligned = False
        
        elif phase == "ACCUMULATION" and major_trend == "BULLISH":
            # Accumulation aligned with bullish trend - boost confidence
            confidence = min(95, confidence * 1.1)
            trend_aligned = True
        
        elif phase == "DISTRIBUTION" and major_trend == "BEARISH":
            # Distribution aligned with bearish trend - boost confidence
            confidence = min(95, confidence * 1.1)
            trend_aligned = True
    
    # === VOLUME PROFILE VALIDATION ===
    # Boost confidence if range is validated by volume profile
    if trading_range.is_valid and trading_range.volume_validated:
        confidence = min(95, confidence * 1.1)
    
    return WyckoffPhase(
        phase=phase,
        confidence=round(confidence, 1),
        events=events,
        trading_range=trading_range if trading_range.is_valid else None,
        trend_aligned=trend_aligned
    )


def calculate_wyckoff_score(wyckoff: WyckoffPhase) -> int:
    """
    Calculate score modifier based on Wyckoff analysis.
    
    Args:
        wyckoff: Wyckoff analysis result
    
    Returns:
        Score modifier (-15 to +15)
    """
    score = 0
    
    # Score based on phase
    phase_scores = {
        "ACCUMULATION": 8,
        "MARKUP": 5,
        "DISTRIBUTION": -8,
        "MARKDOWN": -5,
        "RANGING": 0
    }
    score += phase_scores.get(wyckoff.phase, 0)
    
    # Score based on events
    for event in wyckoff.events:
        if event.event_type == "SPRING":
            base = 10 if event.strength == "STRONG" else 7 if event.strength == "MEDIUM" else 4
            score += base
        elif event.event_type == "UPTHRUST":
            base = 10 if event.strength == "STRONG" else 7 if event.strength == "MEDIUM" else 4
            score -= base
        elif event.event_type == "SOS":
            score += 5 if event.strength == "STRONG" else 3
        elif event.event_type == "SOW":
            score -= 5 if event.strength == "STRONG" else 3
    
    # Adjust by confidence
    confidence_multiplier = wyckoff.confidence / 100
    score = int(score * confidence_multiplier)
    
    return max(-15, min(15, score))


def calculate_wyckoff_score_v2(wyckoff: WyckoffPhase) -> int:
    """
    Calculate score modifier based on Wyckoff analysis.
    
    Enhanced v2.0: Uses strength_score and trend alignment.
    
    Args:
        wyckoff: Wyckoff analysis result
    
    Returns:
        Score modifier (-15 to +15)
    """
    score = 0
    
    # Score based on phase
    phase_scores = {
        "ACCUMULATION": 8,
        "MARKUP": 5,
        "DISTRIBUTION": -8,
        "MARKDOWN": -5,
        "RANGING": 0
    }
    base_phase_score = phase_scores.get(wyckoff.phase, 0)
    
    # Apply trend alignment penalty/bonus
    if not wyckoff.trend_aligned:
        base_phase_score = int(base_phase_score * 0.5)  # 50% penalty for misaligned
    
    score += base_phase_score
    
    # Score based on events (using strength_score if available)
    for event in wyckoff.events:
        if event.event_type == "SPRING":
            # Use strength_score for more granular scoring
            if event.strength_score > 0:
                base = int(event.strength_score / 10)  # 0-10 based on 0-100 score
            else:
                base = 10 if event.strength == "STRONG" else 7 if event.strength == "MEDIUM" else 4
            score += base
        elif event.event_type == "UPTHRUST":
            if event.strength_score > 0:
                base = int(event.strength_score / 10)
            else:
                base = 10 if event.strength == "STRONG" else 7 if event.strength == "MEDIUM" else 4
            score -= base
        elif event.event_type == "SOS":
            score += 5 if event.strength == "STRONG" else 3
        elif event.event_type == "SOW":
            score -= 5 if event.strength == "STRONG" else 3
    
    # Adjust by confidence
    confidence_multiplier = wyckoff.confidence / 100
    score = int(score * confidence_multiplier)
    
    return max(-15, min(15, score))


def analyze_wyckoff(highs: np.ndarray, lows: np.ndarray,
                     closes: np.ndarray, volumes: np.ndarray,
                     lookback: int = 50,
                     volume_profile: Optional[Dict] = None) -> Dict:
    """
    Main Wyckoff analysis function.
    
    Enhanced v2.0:
    - Calculates MM200 internally
    - Accepts Volume Profile data for validation
    - Returns enhanced analysis with trend alignment info
    
    Args:
        highs: Array of highs
        lows: Array of lows
        closes: Array of closes
        volumes: Array of volumes
        lookback: Analysis period
        volume_profile: Optional dict with 'poc', 'vah', 'val' keys
    
    Returns:
        Dict with complete Wyckoff analysis
    """
    # Calculate MM200 for trend filter
    mm200 = calculate_mm200(closes)
    current_price = closes[-1]
    
    # Extract Volume Profile data if provided
    poc = volume_profile.get("poc") if volume_profile else None
    vah = volume_profile.get("vah") if volume_profile else None
    val = volume_profile.get("val") if volume_profile else None
    
    # Determine phase with all enhancements
    wyckoff = determine_wyckoff_phase(
        highs, lows, closes, volumes, lookback,
        mm200=mm200, poc=poc, vah=vah, val=val
    )
    
    # Analyze volume
    volume_char = analyze_volume_character(volumes, closes)
    
    # Calculate score using enhanced v2 scoring
    score_modifier = calculate_wyckoff_score_v2(wyckoff)
    
    # Get trend info
    major_trend = get_trend_direction(current_price, mm200)
    
    # Generate summary
    user_summary = _generate_wyckoff_summary_v2(wyckoff, volume_char, mm200, major_trend)
    
    # Prepare events for response (including strength_score)
    events_data = []
    for event in wyckoff.events:
        events_data.append({
            "type": event.event_type,
            "price": event.price,
            "strength": event.strength,
            "strength_score": event.strength_score,
            "volume_confirmation": event.volume_confirmation
        })
    
    # Prepare trading range
    range_data = None
    if wyckoff.trading_range:
        range_data = {
            "high": wyckoff.trading_range.high,
            "low": wyckoff.trading_range.low,
            "duration_bars": wyckoff.trading_range.duration_bars,
            "touches_high": wyckoff.trading_range.touches_high,
            "touches_low": wyckoff.trading_range.touches_low,
            "volume_validated": wyckoff.trading_range.volume_validated,
            "atr_tolerance": wyckoff.trading_range.atr_tolerance
        }
    
    return {
        "phase": wyckoff.phase,
        "confidence": wyckoff.confidence,
        "trend_aligned": wyckoff.trend_aligned,
        "major_trend": major_trend,
        "mm200": round(mm200, 2) if mm200 else None,
        "trading_range": range_data,
        "events": events_data,
        "volume_character": volume_char,
        "score_modifier": score_modifier,
        "user_summary": user_summary
    }


def _generate_wyckoff_summary_v2(wyckoff: WyckoffPhase, volume_char: Dict,
                                  mm200: Optional[float], major_trend: str) -> str:
    """
    Generate user-friendly summary in Portuguese.
    
    Enhanced v2.0: Includes trend alignment info.
    """
    parts = []
    
    # Main phase
    phase_map = {
        "ACCUMULATION": "📈 ACUMULAÇÃO",
        "MARKUP": "🚀 ALTA (Tendência de alta)",
        "DISTRIBUTION": "📉 DISTRIBUIÇÃO",
        "MARKDOWN": "🔻 BAIXA (Tendência de baixa)",
        "RANGING": "↔️ Lateral/Indefinido"
    }
    
    phase_text = phase_map.get(wyckoff.phase, wyckoff.phase)
    confidence_text = f"{wyckoff.confidence:.0f}% confiança"
    
    # Add trend alignment warning if misaligned
    if not wyckoff.trend_aligned and mm200 is not None:
        alignment_warning = " ⚠️ (contra tendência maior)"
        parts.append(f"Wyckoff: {phase_text} ({confidence_text}){alignment_warning}")
    else:
        parts.append(f"Wyckoff: {phase_text} ({confidence_text})")
    
    # MM200 trend info
    if mm200 is not None:
        trend_emoji = "🐂" if major_trend == "BULLISH" else "🐻" if major_trend == "BEARISH" else "➖"
        trend_text = "Alta" if major_trend == "BULLISH" else "Baixa" if major_trend == "BEARISH" else "Neutro"
        parts.append(f"Tendência (MM200): {trend_emoji} {trend_text}")
    
    # Detected events (with strength score)
    for event in wyckoff.events:
        if event.event_type == "SPRING":
            emoji = "🎯" if event.strength == "STRONG" else "💡"
            score_text = f" (força: {event.strength_score:.0f}%)" if event.strength_score > 0 else ""
            parts.append(f"{emoji} SPRING detectado em {event.price:.2f}{score_text} - Sinal de COMPRA")
        elif event.event_type == "UPTHRUST":
            emoji = "⚠️" if event.strength == "STRONG" else "❗"
            score_text = f" (força: {event.strength_score:.0f}%)" if event.strength_score > 0 else ""
            parts.append(f"{emoji} UPTHRUST detectado em {event.price:.2f}{score_text} - Sinal de VENDA")
        elif event.event_type == "SOS":
            parts.append(f"✅ Sinal de Força (SOS) em {event.price:.2f} - Confirmação altista")
        elif event.event_type == "SOW":
            parts.append(f"🚫 Sinal de Fraqueza (SOW) em {event.price:.2f} - Confirmação baixista")
    
    # Trading range (with validation info)
    if wyckoff.trading_range:
        tr = wyckoff.trading_range
        validation_text = " ✅" if tr.volume_validated else ""
        parts.append(f"Range: {tr.low:.2f} - {tr.high:.2f} ({tr.touches_low}x suporte, {tr.touches_high}x resistência){validation_text}")
    
    # Volume character - translate the interpretation
    vol_interpretation = volume_char['interpretation']
    vol_translations = {
        "Accumulation - Smart Money buying on rallies": "Acumulação - Smart Money comprando nas altas",
        "Distribution - Smart Money selling on declines": "Distribuição - Smart Money vendendo nas quedas",
        "High volatility - Battle between buyers and sellers": "Alta volatilidade - Batalha entre compradores e vendedores",
        "Indecision - No clear volume pattern": "Indecisão - Sem padrão claro de volume",
        "Insufficient data": "Dados insuficientes"
    }
    vol_text = vol_translations.get(vol_interpretation, vol_interpretation)
    parts.append(f"Volume: {vol_text}")
    
    return " | ".join(parts)


# Keep old function for backwards compatibility
def _generate_wyckoff_summary(wyckoff: WyckoffPhase, volume_char: Dict) -> str:
    """Legacy summary generator for backwards compatibility."""
    return _generate_wyckoff_summary_v2(wyckoff, volume_char, None, "NEUTRAL")


# Keep old scoring function for backwards compatibility
def calculate_wyckoff_score(wyckoff: WyckoffPhase) -> int:
    """Legacy score calculator for backwards compatibility."""
    return calculate_wyckoff_score_v2(wyckoff)
