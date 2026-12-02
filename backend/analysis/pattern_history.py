"""
Pattern Recognition with History - Detects recurring patterns

Analyzes the backtesting history to identify:
- Indicator combinations that historically produced good returns
- Regimes + structures that work best
- Score ranges that perform well
- Repeated setups (RSI oversold + high volume = good buy?)

Includes:
- Temporal weighting (decay): more recent recommendations weigh more
- Cache with a 1h TTL to avoid repeated queries
"""

import time
from datetime import datetime
from typing import Dict, List, Optional
from analysis.backtesting import _get_db


# ---------------------------------------------------------------------------
# Simple TTL cache
# ---------------------------------------------------------------------------
_cache: Dict[str, tuple] = {}  # key -> (result, expiry_timestamp)
_CACHE_TTL = 3600  # 1 hour


def _cache_get(key: str) -> Optional[Dict]:
    """Return cached value if still valid, else None."""
    entry = _cache.get(key)
    if entry is None:
        return None
    result, expiry = entry
    if time.time() > expiry:
        _cache.pop(key, None)
        return None
    return result


def _cache_set(key: str, value: Dict) -> None:
    """Store value in cache with TTL."""
    _cache[key] = (value, time.time() + _CACHE_TTL)


# ---------------------------------------------------------------------------
# Temporal decay helper
# ---------------------------------------------------------------------------

def _weighted_win_rate(rows, return_col: str = "return_5d") -> Optional[Dict]:
    """
    Calculate win rate with temporal decay weighting.

    Weight = 1 / (1 + days_ago / 30)
    Rows MUST be ordered by timestamp DESC and have 'timestamp' and return_col.

    Returns dict with win_rate, avg_return, sample_size or None if insufficient data.
    """
    now = datetime.now()
    total_weight = 0.0
    positive_weight = 0.0
    weighted_return_sum = 0.0
    count = 0

    for r in rows:
        ret = r[return_col]
        if ret is None:
            continue

        # Parse timestamp for decay
        try:
            ts = datetime.fromisoformat(r["timestamp"])
            days_ago = max(0, (now - ts).days)
        except Exception:
            days_ago = 0

        weight = 1.0 / (1.0 + days_ago / 30.0)
        total_weight += weight
        weighted_return_sum += ret * weight
        if ret > 0:
            positive_weight += weight
        count += 1

    if count < 3 or total_weight == 0:
        return None

    return {
        "win_rate": round(positive_weight / total_weight * 100, 1),
        "avg_return": round(weighted_return_sum / total_weight, 2),
        "sample_size": count,
    }


# ---------------------------------------------------------------------------
# Main function
# ---------------------------------------------------------------------------

def detect_historical_patterns(
    ticker: str,
    current_score: int,
    current_regime: str = None,
    current_structure: str = None,
    current_confluence: float = 0,
) -> Dict:
    """
    Detects historical patterns relevant to the current analysis.

    Uses a 1h TTL cache and temporal weights (decay) for queries.

    Args:
        ticker: Analyzed stock
        current_score: Current analysis score
        current_regime: Current market regime
        current_structure: Current market structure
        current_confluence: Current confluence ratio

    Returns:
        Dict with detected patterns and insights
    """
    cache_key = f"{ticker}:{current_score}:{current_regime}:{current_structure}:{current_confluence:.1f}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    conn = _get_db()
    try:
        patterns = []

        # --- 1. Score range similar ---
        score_pattern = _analyze_score_range(conn, current_score)
        if score_pattern:
            patterns.append(score_pattern)

        # --- 2. Same regime ---
        if current_regime:
            regime_pattern = _analyze_regime(conn, current_regime)
            if regime_pattern:
                patterns.append(regime_pattern)

        # --- 3. Combined regime + structure ---
        if current_regime and current_structure:
            combo = _analyze_regime_structure_combo(
                conn, current_regime, current_structure
            )
            if combo:
                patterns.append(combo)

        # --- 4. Similar confluence ---
        confluence_pattern = _analyze_confluence_range(conn, current_confluence)
        if confluence_pattern:
            patterns.append(confluence_pattern)

        # --- 5. Ticker pattern ---
        ticker_pattern = _analyze_ticker_pattern(conn, ticker)
        if ticker_pattern:
            patterns.append(ticker_pattern)

        # Confidence score based on the patterns
        confidence_adjustment = sum(p.get("adjustment", 0) for p in patterns)
        confidence_adjustment = max(-10, min(10, confidence_adjustment))

        result = {
            "patterns": patterns,
            "total_patterns": len(patterns),
            "confidence_adjustment": confidence_adjustment,
            "has_strong_pattern": any(p.get("strength") == "FORTE" for p in patterns),
        }

        _cache_set(cache_key, result)
        return result

    finally:
        conn.close()


def _analyze_score_range(conn, score: int) -> Optional[Dict]:
    """Analyzes the history of recommendations in the same score range (with decay)."""
    low = max(0, score - 10)
    high = min(100, score + 10)

    rows = conn.execute("""
        SELECT recommendation, timestamp, return_5d, return_20d
        FROM recommendations
        WHERE score BETWEEN ? AND ? AND return_5d IS NOT NULL
        ORDER BY timestamp DESC LIMIT 30
    """, (low, high)).fetchall()

    if len(rows) < 3:
        return None

    stats = _weighted_win_rate(rows, "return_5d")
    if stats is None:
        return None

    win_rate = stats["win_rate"]
    strength = "FORTE" if win_rate > 70 else "MODERADO" if win_rate > 50 else "FRACO"
    adjustment = 3 if win_rate > 70 else 1 if win_rate > 55 else -2 if win_rate < 35 else 0

    return {
        "type": "SCORE_RANGE",
        "description": f"Score {low}-{high}: {win_rate}% win rate em {stats['sample_size']} análises",
        "win_rate": win_rate,
        "avg_return": stats["avg_return"],
        "sample_size": stats["sample_size"],
        "strength": strength,
        "adjustment": adjustment,
    }


def _analyze_regime(conn, regime: str) -> Optional[Dict]:
    """Analyzes performance in the current market regime (with decay)."""
    rows = conn.execute("""
        SELECT recommendation, timestamp, return_5d
        FROM recommendations
        WHERE regime = ? AND return_5d IS NOT NULL
          AND recommendation = 'COMPRA'
        ORDER BY timestamp DESC LIMIT 20
    """, (regime,)).fetchall()

    if len(rows) < 3:
        return None

    stats = _weighted_win_rate(rows, "return_5d")
    if stats is None:
        return None

    win_rate = stats["win_rate"]
    strength = "FORTE" if win_rate > 65 else "MODERADO" if win_rate > 45 else "FRACO"
    adjustment = 2 if win_rate > 65 else -2 if win_rate < 35 else 0

    return {
        "type": "REGIME",
        "description": f"Compras em {regime}: {win_rate}% win rate",
        "win_rate": win_rate,
        "avg_return": stats["avg_return"],
        "sample_size": stats["sample_size"],
        "strength": strength,
        "adjustment": adjustment,
    }


def _analyze_regime_structure_combo(
    conn, regime: str, structure: str
) -> Optional[Dict]:
    """Analyzes the regime + structure combination (with decay)."""
    rows = conn.execute("""
        SELECT recommendation, timestamp, return_5d
        FROM recommendations
        WHERE regime = ? AND structure = ? AND return_5d IS NOT NULL
        ORDER BY timestamp DESC LIMIT 15
    """, (regime, structure)).fetchall()

    if len(rows) < 3:
        return None

    stats = _weighted_win_rate(rows, "return_5d")
    if stats is None:
        return None

    win_rate = stats["win_rate"]
    strength = "FORTE" if win_rate > 70 else "MODERADO" if win_rate > 50 else "FRACO"
    adjustment = 3 if win_rate > 70 else -3 if win_rate < 30 else 0

    return {
        "type": "REGIME_STRUCTURE",
        "description": f"{regime} + {structure}: {win_rate}% win rate",
        "win_rate": win_rate,
        "avg_return": stats["avg_return"],
        "sample_size": stats["sample_size"],
        "strength": strength,
        "adjustment": adjustment,
    }


def _analyze_confluence_range(conn, confluence: float) -> Optional[Dict]:
    """Analyzes performance with similar confluence (with decay)."""
    low = max(-1.0, confluence - 0.2)
    high = min(1.0, confluence + 0.2)

    rows = conn.execute("""
        SELECT recommendation, timestamp, return_5d
        FROM recommendations
        WHERE confluence_ratio BETWEEN ? AND ? AND return_5d IS NOT NULL
          AND recommendation = 'COMPRA'
        ORDER BY timestamp DESC LIMIT 20
    """, (low, high)).fetchall()

    if len(rows) < 3:
        return None

    stats = _weighted_win_rate(rows, "return_5d")
    if stats is None:
        return None

    win_rate = stats["win_rate"]
    strength = "FORTE" if win_rate > 65 else "MODERADO" if win_rate > 45 else "FRACO"
    adjustment = 2 if win_rate > 65 else -1 if win_rate < 35 else 0

    return {
        "type": "CONFLUENCE",
        "description": f"Confluência {low:.1f} a {high:.1f}: {win_rate}% win rate",
        "win_rate": win_rate,
        "avg_return": stats["avg_return"],
        "sample_size": stats["sample_size"],
        "strength": strength,
        "adjustment": adjustment,
    }


def _analyze_ticker_pattern(conn, ticker: str) -> Optional[Dict]:
    """Analyzes the ticker-specific pattern (with decay)."""
    rows = conn.execute("""
        SELECT recommendation, timestamp, score, return_5d, return_20d
        FROM recommendations
        WHERE ticker = ? AND return_5d IS NOT NULL
        ORDER BY timestamp DESC LIMIT 10
    """, (ticker,)).fetchall()

    if len(rows) < 2:
        return None

    stats = _weighted_win_rate(rows, "return_5d")
    if stats is None:
        # Fallback for 2 rows (min 3 in _weighted_win_rate)
        returns = [r["return_5d"] for r in rows if r["return_5d"] is not None]
        if not returns:
            return None
        avg_return = sum(returns) / len(returns)
        positive = sum(1 for r in returns if r > 0)
        win_rate = round(positive / len(returns) * 100, 1)
        sample_size = len(returns)
    else:
        win_rate = stats["win_rate"]
        avg_return = stats["avg_return"]
        sample_size = stats["sample_size"]

    # Check the hit trend (improving or worsening)
    returns = [r["return_5d"] for r in rows if r["return_5d"] is not None]
    recent = returns[:3]
    overall_avg = sum(returns) / len(returns) if returns else 0
    trend = "MELHORANDO" if recent and sum(recent) / len(recent) > overall_avg else "ESTAVEL"

    strength = "FORTE" if win_rate > 70 else "MODERADO" if win_rate > 50 else "FRACO"
    adjustment = 2 if win_rate > 70 else -2 if win_rate < 30 else 0

    return {
        "type": "TICKER",
        "description": f"{ticker}: {win_rate}% win rate em {sample_size} análises ({trend})",
        "win_rate": win_rate,
        "avg_return": round(avg_return, 2),
        "sample_size": sample_size,
        "strength": strength,
        "trend": trend,
        "adjustment": adjustment,
    }
