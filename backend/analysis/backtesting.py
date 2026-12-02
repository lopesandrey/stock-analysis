"""
Backtesting Engine - Records and evaluates recommendations

Records each recommendation in SQLite and later checks the actual
result (price after 5, 10, 20 days) to calculate accuracy.

Enables auto-calibration of the thresholds over time.
"""

import sqlite3
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
import pandas as pd

from services.price_service import get_historical_price


DB_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "backtesting.db")


@dataclass
class RecommendationRecord:
    """Record of a recommendation."""
    ticker: str
    timestamp: str
    interval: str
    price_at_recommendation: float
    score: int
    recommendation: str  # COMPRA, AGUARDAR, EVITAR, etc. (buy, wait, avoid)
    stars: int
    regime: str
    structure: str
    confluence_ratio: float
    has_fundamental: bool
    fundamental_score: Optional[int] = None
    # Future results (filled in by the verification job)
    price_5d: Optional[float] = None
    price_10d: Optional[float] = None
    price_20d: Optional[float] = None
    return_5d: Optional[float] = None
    return_10d: Optional[float] = None
    return_20d: Optional[float] = None
    was_correct: Optional[bool] = None


def _get_db() -> sqlite3.Connection:
    """Gets the database connection."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    _create_tables(conn)
    return conn


def _create_tables(conn: sqlite3.Connection):
    """Creates the tables if they do not exist."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            interval TEXT NOT NULL DEFAULT '1d',
            price_at_recommendation REAL NOT NULL,
            score INTEGER NOT NULL,
            recommendation TEXT NOT NULL,
            stars INTEGER NOT NULL,
            regime TEXT,
            structure TEXT,
            confluence_ratio REAL DEFAULT 0,
            has_fundamental INTEGER DEFAULT 0,
            fundamental_score INTEGER,
            price_5d REAL,
            price_10d REAL,
            price_20d REAL,
            return_5d REAL,
            return_10d REAL,
            return_20d REAL,
            was_correct INTEGER,
            scanner_opportunity_id INTEGER DEFAULT NULL,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # Migration: add scanner_opportunity_id if missing
    existing_cols = {
        row[1] for row in conn.execute("PRAGMA table_info(recommendations)").fetchall()
    }
    if "scanner_opportunity_id" not in existing_cols:
        conn.execute("ALTER TABLE recommendations ADD COLUMN scanner_opportunity_id INTEGER DEFAULT NULL")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS accuracy_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            period TEXT NOT NULL,
            total_recommendations INTEGER DEFAULT 0,
            total_buy_recommendations INTEGER DEFAULT 0,
            correct_buys INTEGER DEFAULT 0,
            accuracy_5d REAL,
            accuracy_10d REAL,
            accuracy_20d REAL,
            avg_return_buy_5d REAL,
            avg_return_buy_10d REAL,
            avg_return_buy_20d REAL,
            calculated_at TEXT DEFAULT (datetime('now'))
        )
    """)
    conn.commit()


def record_recommendation(
    ticker: str,
    price: float,
    score: int,
    recommendation: str,
    stars: int,
    interval: str = "1d",
    regime: str = None,
    structure: str = None,
    confluence_ratio: float = 0,
    has_fundamental: bool = False,
    fundamental_score: int = None,
    scanner_opportunity_id: int = None,
) -> int:
    """
    Records a recommendation for future tracking.

    Args:
        ticker: Stock code
        price: Price at the time of the recommendation
        score: Final score
        recommendation: Recommendation (COMPRA, AGUARDAR, etc.)
        stars: Number of stars
        interval: Timeframe
        regime: Market regime
        structure: Market structure
        confluence_ratio: Confluence ratio
        has_fundamental: Whether fundamental analysis was included
        fundamental_score: Fundamental score
        scanner_opportunity_id: Scanner opportunity ID (if it came from the scanner)

    Returns:
        Record ID
    """
    conn = _get_db()
    try:
        cursor = conn.execute("""
            INSERT INTO recommendations
            (ticker, timestamp, interval, price_at_recommendation, score,
             recommendation, stars, regime, structure, confluence_ratio,
             has_fundamental, fundamental_score, scanner_opportunity_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ticker,
            datetime.now().isoformat(),
            interval,
            price,
            score,
            recommendation,
            stars,
            regime,
            structure,
            confluence_ratio,
            1 if has_fundamental else 0,
            fundamental_score,
            scanner_opportunity_id,
        ))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def update_recommendation_results(rec_id: int, price_5d: float = None,
                                   price_10d: float = None,
                                   price_20d: float = None,
                                   original_price: float = 0) -> None:
    """
    Updates the results of a recommendation with future prices.

    Args:
        rec_id: Record ID
        price_5d: Price after 5 days
        price_10d: Price after 10 days
        price_20d: Price after 20 days
        original_price: Original price of the recommendation
    """
    conn = _get_db()
    try:
        updates = []
        params = []

        if price_5d is not None and original_price > 0:
            return_5d = ((price_5d - original_price) / original_price) * 100
            updates.extend(["price_5d = ?", "return_5d = ?"])
            params.extend([price_5d, round(return_5d, 2)])

        if price_10d is not None and original_price > 0:
            return_10d = ((price_10d - original_price) / original_price) * 100
            updates.extend(["price_10d = ?", "return_10d = ?"])
            params.extend([price_10d, round(return_10d, 2)])

        if price_20d is not None and original_price > 0:
            return_20d = ((price_20d - original_price) / original_price) * 100
            updates.extend(["price_20d = ?", "return_20d = ?"])
            params.extend([price_20d, round(return_20d, 2)])

        if updates:
            params.append(rec_id)
            conn.execute(
                f"UPDATE recommendations SET {', '.join(updates)} WHERE id = ?",
                params
            )
            conn.commit()
    finally:
        conn.close()


def get_pending_verifications(days_ago: int = 5) -> List[Dict]:
    """
    Gets recommendations that need a result check.

    Args:
        days_ago: How many days back to search

    Returns:
        List of pending recommendations
    """
    conn = _get_db()
    try:
        cutoff = (datetime.now() - timedelta(days=days_ago + 1)).isoformat()
        rows = conn.execute("""
            SELECT id, ticker, timestamp, price_at_recommendation,
                   score, recommendation, stars,
                   price_5d, price_10d, price_20d
            FROM recommendations
            WHERE timestamp < ?
              AND (price_5d IS NULL OR price_10d IS NULL OR price_20d IS NULL)
            ORDER BY timestamp ASC
            LIMIT 50
        """, (cutoff,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_accuracy_stats(last_n: int = 100) -> Dict:
    """
    Calculates accuracy statistics for the last N recommendations.

    Args:
        last_n: Number of recent recommendations to consider

    Returns:
        Dict with accuracy statistics
    """
    conn = _get_db()
    try:
        # Total recommendations with a result
        rows = conn.execute("""
            SELECT recommendation, return_5d, return_10d, return_20d
            FROM recommendations
            WHERE return_5d IS NOT NULL
            ORDER BY timestamp DESC
            LIMIT ?
        """, (last_n,)).fetchall()

        if not rows:
            return {
                "total_evaluated": 0,
                "message": "Sem dados suficientes para avaliar acurácia"
            }

        total = len(rows)
        buys = [r for r in rows if r["recommendation"] == "COMPRA"]
        avoids = [r for r in rows if r["recommendation"] in ("EVITAR", "VENDA")]

        # Accuracy of buys (positive return = hit)
        buy_correct_5d = sum(1 for r in buys if r["return_5d"] and r["return_5d"] > 0)
        buy_correct_10d = sum(1 for r in buys if r["return_10d"] and r["return_10d"] > 0)
        buy_correct_20d = sum(1 for r in buys if r["return_20d"] and r["return_20d"] > 0)

        # Average return of buys
        buy_returns_5d = [r["return_5d"] for r in buys if r["return_5d"] is not None]
        buy_returns_10d = [r["return_10d"] for r in buys if r["return_10d"] is not None]
        buy_returns_20d = [r["return_20d"] for r in buys if r["return_20d"] is not None]

        # Accuracy of avoids (negative return = hit)
        avoid_correct_5d = sum(1 for r in avoids if r["return_5d"] and r["return_5d"] < 0)

        total_buys = len(buys)
        total_avoids = len(avoids)

        return {
            "total_evaluated": total,
            "total_buys": total_buys,
            "total_avoids": total_avoids,
            "buy_accuracy_5d": round(buy_correct_5d / total_buys * 100, 1) if total_buys else None,
            "buy_accuracy_10d": round(buy_correct_10d / total_buys * 100, 1) if total_buys else None,
            "buy_accuracy_20d": round(buy_correct_20d / total_buys * 100, 1) if total_buys else None,
            "avg_buy_return_5d": round(sum(buy_returns_5d) / len(buy_returns_5d), 2) if buy_returns_5d else None,
            "avg_buy_return_10d": round(sum(buy_returns_10d) / len(buy_returns_10d), 2) if buy_returns_10d else None,
            "avg_buy_return_20d": round(sum(buy_returns_20d) / len(buy_returns_20d), 2) if buy_returns_20d else None,
            "avoid_accuracy_5d": round(avoid_correct_5d / total_avoids * 100, 1) if total_avoids else None,
        }
    finally:
        conn.close()


def get_dashboard_stats() -> Dict:
    """
    Returns complete statistics for the performance dashboard.

    Includes:
    - General metrics (total, accuracy, average return)
    - Distribution by recommendation
    - Performance by ticker (top/worst)
    - Recommendation timeline
    - Score distribution
    - Performance by market regime
    """
    conn = _get_db()
    try:
        # --- General metrics ---
        all_rows = conn.execute("""
            SELECT * FROM recommendations
            ORDER BY timestamp DESC
        """).fetchall()
        all_recs = [dict(r) for r in all_rows]
        total = len(all_recs)

        evaluated = [r for r in all_recs if r.get("return_5d") is not None]
        total_evaluated = len(evaluated)

        # --- Distribution by recommendation ---
        rec_distribution = {}
        for r in all_recs:
            rec = r["recommendation"]
            if rec not in rec_distribution:
                rec_distribution[rec] = {"count": 0, "avg_score": 0, "scores": []}
            rec_distribution[rec]["count"] += 1
            rec_distribution[rec]["scores"].append(r["score"])

        for rec, data in rec_distribution.items():
            data["avg_score"] = round(sum(data["scores"]) / len(data["scores"]), 1)
            del data["scores"]

        # --- Performance by ticker ---
        ticker_stats = {}
        for r in all_recs:
            t = r["ticker"]
            if t not in ticker_stats:
                ticker_stats[t] = {
                    "ticker": t,
                    "count": 0,
                    "avg_score": 0,
                    "scores": [],
                    "returns_5d": [],
                    "returns_20d": [],
                    "last_recommendation": None,
                    "last_score": None,
                }
            ticker_stats[t]["count"] += 1
            ticker_stats[t]["scores"].append(r["score"])
            if r.get("return_5d") is not None:
                ticker_stats[t]["returns_5d"].append(r["return_5d"])
            if r.get("return_20d") is not None:
                ticker_stats[t]["returns_20d"].append(r["return_20d"])
            if ticker_stats[t]["last_recommendation"] is None:
                ticker_stats[t]["last_recommendation"] = r["recommendation"]
                ticker_stats[t]["last_score"] = r["score"]

        ticker_performance = []
        for t, data in ticker_stats.items():
            entry = {
                "ticker": data["ticker"],
                "count": data["count"],
                "avg_score": round(sum(data["scores"]) / len(data["scores"]), 1),
                "avg_return_5d": round(sum(data["returns_5d"]) / len(data["returns_5d"]), 2) if data["returns_5d"] else None,
                "avg_return_20d": round(sum(data["returns_20d"]) / len(data["returns_20d"]), 2) if data["returns_20d"] else None,
                "last_recommendation": data["last_recommendation"],
                "last_score": data["last_score"],
            }
            ticker_performance.append(entry)

        # Sort by 5d return (best first)
        best_tickers = sorted(
            [t for t in ticker_performance if t["avg_return_5d"] is not None],
            key=lambda x: x["avg_return_5d"],
            reverse=True
        )[:10]

        worst_tickers = sorted(
            [t for t in ticker_performance if t["avg_return_5d"] is not None],
            key=lambda x: x["avg_return_5d"],
        )[:10]

        # --- Timeline (last 50 recommendations) ---
        timeline = []
        for r in all_recs[:50]:
            timeline.append({
                "ticker": r["ticker"],
                "timestamp": r["timestamp"],
                "score": r["score"],
                "recommendation": r["recommendation"],
                "stars": r["stars"],
                "return_5d": r.get("return_5d"),
                "return_20d": r.get("return_20d"),
                "was_correct": bool(r["was_correct"]) if r.get("was_correct") is not None else None,
            })

        # --- Score distribution ---
        score_buckets = {"0-20": 0, "21-40": 0, "41-60": 0, "61-80": 0, "81-100": 0}
        for r in all_recs:
            s = r["score"]
            if s <= 20:
                score_buckets["0-20"] += 1
            elif s <= 40:
                score_buckets["21-40"] += 1
            elif s <= 60:
                score_buckets["41-60"] += 1
            elif s <= 80:
                score_buckets["61-80"] += 1
            else:
                score_buckets["81-100"] += 1

        score_distribution = [
            {"range": k, "count": v} for k, v in score_buckets.items()
        ]

        # --- Performance by regime ---
        regime_stats = {}
        for r in evaluated:
            regime = r.get("regime") or "UNKNOWN"
            if regime not in regime_stats:
                regime_stats[regime] = {"count": 0, "returns_5d": [], "correct": 0}
            regime_stats[regime]["count"] += 1
            if r.get("return_5d") is not None:
                regime_stats[regime]["returns_5d"].append(r["return_5d"])
            if r.get("was_correct"):
                regime_stats[regime]["correct"] += 1

        regime_performance = []
        for regime, data in regime_stats.items():
            regime_performance.append({
                "regime": regime,
                "count": data["count"],
                "avg_return_5d": round(sum(data["returns_5d"]) / len(data["returns_5d"]), 2) if data["returns_5d"] else None,
                "accuracy": round(data["correct"] / data["count"] * 100, 1) if data["count"] else None,
            })

        # --- Overall accuracy (reuses existing logic) ---
        buys = [r for r in evaluated if r["recommendation"] == "COMPRA"]
        avoids = [r for r in evaluated if r["recommendation"] in ("EVITAR", "VENDA")]
        buy_correct_5d = sum(1 for r in buys if r.get("return_5d") and r["return_5d"] > 0)
        buy_correct_20d = sum(1 for r in buys if r.get("return_20d") and r["return_20d"] > 0)
        buy_returns_5d = [r["return_5d"] for r in buys if r.get("return_5d") is not None]
        buy_returns_20d = [r["return_20d"] for r in buys if r.get("return_20d") is not None]

        return {
            "overview": {
                "total_recommendations": total,
                "total_evaluated": total_evaluated,
                "total_buys": len(buys),
                "total_avoids": len(avoids),
                "buy_accuracy_5d": round(buy_correct_5d / len(buys) * 100, 1) if buys else None,
                "buy_accuracy_20d": round(buy_correct_20d / len(buys) * 100, 1) if buys else None,
                "avg_buy_return_5d": round(sum(buy_returns_5d) / len(buy_returns_5d), 2) if buy_returns_5d else None,
                "avg_buy_return_20d": round(sum(buy_returns_20d) / len(buy_returns_20d), 2) if buy_returns_20d else None,
            },
            "rec_distribution": rec_distribution,
            "score_distribution": score_distribution,
            "best_tickers": best_tickers,
            "worst_tickers": worst_tickers,
            "all_tickers": sorted(ticker_performance, key=lambda x: x["count"], reverse=True),
            "regime_performance": regime_performance,
            "timeline": timeline,
        }
    finally:
        conn.close()


def get_recent_recommendations(ticker: str = None, limit: int = 20) -> List[Dict]:
    """
    Gets recent recommendations.

    Args:
        ticker: Filter by ticker (optional)
        limit: Maximum number of results

    Returns:
        List of recommendations
    """
    conn = _get_db()
    try:
        if ticker:
            rows = conn.execute("""
                SELECT * FROM recommendations
                WHERE ticker = ?
                ORDER BY timestamp DESC LIMIT ?
            """, (ticker, limit)).fetchall()
        else:
            rows = conn.execute("""
                SELECT * FROM recommendations
                ORDER BY timestamp DESC LIMIT ?
            """, (limit,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def verify_pending_recommendations(get_price_fn=None) -> Dict:
    """
    Checks pending recommendations by fetching HISTORICAL prices on the correct dates.

    For each recommendation, calculates the target dates (rec_date + 5/10/20 business days)
    and fetches the closing price on those specific dates via yfinance.

    Args:
        get_price_fn: No longer used (kept for compatibility). Prices are
                      fetched via get_historical_price.

    Returns:
        Dict with counts of the verifications performed
    """
    conn = _get_db()
    try:
        now = datetime.now()
        verified_5d = 0
        verified_10d = 0
        verified_20d = 0
        updated_was_correct = 0
        errors = 0

        # Fetch recommendations that have not been fully verified yet
        rows = conn.execute("""
            SELECT id, ticker, timestamp, price_at_recommendation,
                   recommendation, price_5d, price_10d, price_20d,
                   return_5d, return_10d, return_20d, was_correct
            FROM recommendations
            WHERE price_5d IS NULL OR price_10d IS NULL OR price_20d IS NULL
               OR was_correct IS NULL
            ORDER BY timestamp ASC
            LIMIT 50
        """).fetchall()

        print(f"[Backtesting] Verificando {len(rows)} recomendações pendentes...")

        for row in rows:
            rec = dict(row)
            rec_time = datetime.fromisoformat(rec["timestamp"])
            original_price = rec["price_at_recommendation"]
            ticker = rec["ticker"]

            if original_price <= 0:
                continue

            # Calculate target dates using business days
            try:
                target_5d = pd.bdate_range(start=rec_time.date(), periods=6)[-1].to_pydatetime()
                target_10d = pd.bdate_range(start=rec_time.date(), periods=11)[-1].to_pydatetime()
                target_20d = pd.bdate_range(start=rec_time.date(), periods=21)[-1].to_pydatetime()
            except Exception:
                errors += 1
                continue

            updates = []
            params = []
            new_return_5d = rec.get("return_5d")
            new_return_10d = rec.get("return_10d")
            new_return_20d = rec.get("return_20d")

            # Check 5d if the date has already passed and it has not been filled in yet
            if rec["price_5d"] is None and target_5d.date() <= now.date():
                price = get_historical_price(ticker, target_5d)
                if price is not None and price > 0:
                    ret = round(((price - original_price) / original_price) * 100, 2)
                    updates.extend(["price_5d = ?", "return_5d = ?"])
                    params.extend([price, ret])
                    new_return_5d = ret
                    verified_5d += 1
                else:
                    errors += 1

            # Check 10d INDEPENDENTLY
            if rec["price_10d"] is None and target_10d.date() <= now.date():
                price = get_historical_price(ticker, target_10d)
                if price is not None and price > 0:
                    ret = round(((price - original_price) / original_price) * 100, 2)
                    updates.extend(["price_10d = ?", "return_10d = ?"])
                    params.extend([price, ret])
                    new_return_10d = ret
                    verified_10d += 1
                else:
                    errors += 1

            # Check 20d INDEPENDENTLY
            if rec["price_20d"] is None and target_20d.date() <= now.date():
                price = get_historical_price(ticker, target_20d)
                if price is not None and price > 0:
                    ret = round(((price - original_price) / original_price) * 100, 2)
                    updates.extend(["price_20d = ?", "return_20d = ?"])
                    params.extend([price, ret])
                    new_return_20d = ret
                    verified_20d += 1
                else:
                    errors += 1

            # Calculate was_correct with fallback: 20d > 10d > 5d
            if rec.get("was_correct") is None:
                best_return = new_return_20d if new_return_20d is not None else (
                    new_return_10d if new_return_10d is not None else new_return_5d
                )
                if best_return is not None:
                    recommendation = rec["recommendation"]
                    was_correct = None
                    if recommendation == "COMPRA":
                        was_correct = 1 if best_return > 0 else 0
                    elif recommendation in ("EVITAR", "VENDA"):
                        was_correct = 1 if best_return < 0 else 0

                    if was_correct is not None:
                        updates.append("was_correct = ?")
                        params.append(was_correct)
                        updated_was_correct += 1

            if updates:
                params.append(rec["id"])
                conn.execute(
                    f"UPDATE recommendations SET {', '.join(updates)} WHERE id = ?",
                    params
                )

        conn.commit()

        result = {
            "total_pending": len(rows),
            "verified_5d": verified_5d,
            "verified_10d": verified_10d,
            "verified_20d": verified_20d,
            "updated_was_correct": updated_was_correct,
            "errors": errors,
        }
        print(f"[Backtesting] Verificação completa: {result}")
        return result
    finally:
        conn.close()


def update_accuracy_stats() -> Dict:
    """
    Calculates and persists accuracy statistics in the accuracy_stats table.

    Segments by:
    - Weekly period (YYYY-WNN)
    - Market regime
    - Score range (0-30, 30-55, 55-70, 70-100)

    Returns:
        Dict with a summary of the inserted statistics
    """
    conn = _get_db()
    try:
        # Fetch all evaluated recommendations (with at least return_5d)
        rows = conn.execute("""
            SELECT ticker, timestamp, score, recommendation, regime,
                   return_5d, return_10d, return_20d, was_correct
            FROM recommendations
            WHERE return_5d IS NOT NULL OR return_10d IS NOT NULL OR return_20d IS NOT NULL
            ORDER BY timestamp DESC
        """).fetchall()

        if not rows:
            print("[Backtesting] Nenhuma recomendação avaliada para calcular accuracy_stats")
            return {"inserted": 0}

        recs = [dict(r) for r in rows]

        # Group by week (YYYY-WNN)
        from collections import defaultdict
        weekly_buckets = defaultdict(list)
        for r in recs:
            try:
                ts = datetime.fromisoformat(r["timestamp"])
                week_key = ts.strftime("%Y-W%W")
            except Exception:
                week_key = "UNKNOWN"
            weekly_buckets[week_key].append(r)

        inserted = 0

        for period, period_recs in weekly_buckets.items():
            total = len(period_recs)
            buys = [r for r in period_recs if r["recommendation"] == "COMPRA"]
            total_buys = len(buys)

            correct_buys = sum(1 for r in buys if r.get("was_correct") == 1)

            # Accuracy by horizon for buys
            buys_with_5d = [r for r in buys if r.get("return_5d") is not None]
            buys_with_10d = [r for r in buys if r.get("return_10d") is not None]
            buys_with_20d = [r for r in buys if r.get("return_20d") is not None]

            accuracy_5d = round(sum(1 for r in buys_with_5d if r["return_5d"] > 0) / len(buys_with_5d) * 100, 1) if buys_with_5d else None
            accuracy_10d = round(sum(1 for r in buys_with_10d if r["return_10d"] > 0) / len(buys_with_10d) * 100, 1) if buys_with_10d else None
            accuracy_20d = round(sum(1 for r in buys_with_20d if r["return_20d"] > 0) / len(buys_with_20d) * 100, 1) if buys_with_20d else None

            avg_return_buy_5d = round(sum(r["return_5d"] for r in buys_with_5d) / len(buys_with_5d), 2) if buys_with_5d else None
            avg_return_buy_10d = round(sum(r["return_10d"] for r in buys_with_10d) / len(buys_with_10d), 2) if buys_with_10d else None
            avg_return_buy_20d = round(sum(r["return_20d"] for r in buys_with_20d) / len(buys_with_20d), 2) if buys_with_20d else None

            conn.execute("""
                INSERT INTO accuracy_stats
                (period, total_recommendations, total_buy_recommendations, correct_buys,
                 accuracy_5d, accuracy_10d, accuracy_20d,
                 avg_return_buy_5d, avg_return_buy_10d, avg_return_buy_20d)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                period, total, total_buys, correct_buys,
                accuracy_5d, accuracy_10d, accuracy_20d,
                avg_return_buy_5d, avg_return_buy_10d, avg_return_buy_20d,
            ))
            inserted += 1

        conn.commit()
        print(f"[Backtesting] accuracy_stats atualizada: {inserted} períodos inseridos")
        return {"inserted": inserted, "total_recs_evaluated": len(recs)}
    finally:
        conn.close()
