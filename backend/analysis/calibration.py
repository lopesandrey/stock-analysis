"""
Auto-Calibration System - Adjusts thresholds based on real performance.

Analyzes accuracy_stats and recommendations to determine score ranges
that perform well or poorly, and suggests adjustments to the decision thresholds.

Persists results in the calibration_params table in backtesting.db.
"""

import sqlite3
import os
from datetime import datetime
from typing import Dict, Optional

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "backtesting.db")


def _get_db() -> sqlite3.Connection:
    """Gets the database connection."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    _ensure_calibration_table(conn)
    return conn


def _ensure_calibration_table(conn: sqlite3.Connection):
    """Creates the calibration_params table if it does not exist."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS calibration_params (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            param_name TEXT NOT NULL,
            param_value REAL NOT NULL,
            reason TEXT,
            calculated_at TEXT DEFAULT (datetime('now'))
        )
    """)
    conn.commit()


# Default thresholds (same as scoring.py / composite_scoring.py)
_DEFAULT_THRESHOLDS = {
    "buy_threshold": 55,
    "hold_threshold": 38,
    "stars_5_threshold": 65,
    "stars_4_threshold": 55,
    "stars_3_threshold": 45,
    "stars_2_threshold": 38,
}


def calculate_optimal_thresholds() -> Dict:
    """
    Analyzes real performance by score range and suggests ideal thresholds.

    Examines score ranges (e.g. 55-60, 60-65, ...) for BUY and checks
    their real accuracy. If a range has accuracy < 45%, suggests raising the threshold.

    Returns:
        Dict with recommended thresholds and detailed analysis
    """
    conn = _get_db()
    try:
        # Fetch BUY recommendations with a result
        rows = conn.execute("""
            SELECT score, recommendation, return_5d, return_10d, return_20d, was_correct
            FROM recommendations
            WHERE recommendation = 'COMPRA'
              AND (return_5d IS NOT NULL OR return_10d IS NOT NULL OR return_20d IS NOT NULL)
            ORDER BY timestamp DESC
            LIMIT 200
        """).fetchall()

        if len(rows) < 10:
            return {
                "thresholds": _DEFAULT_THRESHOLDS.copy(),
                "analysis": [],
                "sufficient_data": False,
                "message": "Dados insuficientes para calibração (mínimo 10 compras avaliadas)",
            }

        # Analyze by score ranges
        buckets = [
            (35, 45), (45, 50), (50, 55), (55, 60),
            (60, 65), (65, 70), (70, 75), (75, 85), (85, 100),
        ]

        analysis = []
        for low, high in buckets:
            bucket_rows = [r for r in rows if low <= r["score"] < high]
            if len(bucket_rows) < 3:
                continue

            correct = sum(1 for r in bucket_rows if r["was_correct"])
            total = len(bucket_rows)
            accuracy = round(correct / total * 100, 1)

            returns = [r["return_5d"] for r in bucket_rows if r["return_5d"] is not None]
            avg_return = round(sum(returns) / len(returns), 2) if returns else None

            analysis.append({
                "range": f"{low}-{high}",
                "low": low,
                "high": high,
                "total": total,
                "accuracy": accuracy,
                "avg_return": avg_return,
            })

        # Determine optimal buy threshold
        # Find the lowest score range where accuracy >= 45%
        new_buy_threshold = _DEFAULT_THRESHOLDS["buy_threshold"]
        for bucket in sorted(analysis, key=lambda x: x["low"]):
            if bucket["accuracy"] < 45 and bucket["low"] < new_buy_threshold + 10:
                # This range performs poorly, threshold should be above it
                new_buy_threshold = max(new_buy_threshold, bucket["high"])

        # Cap adjustments: don't move more than 10 points from default
        new_buy_threshold = min(
            new_buy_threshold,
            _DEFAULT_THRESHOLDS["buy_threshold"] + 10,
        )

        thresholds = _DEFAULT_THRESHOLDS.copy()
        thresholds["buy_threshold"] = int(new_buy_threshold)

        return {
            "thresholds": thresholds,
            "analysis": analysis,
            "sufficient_data": True,
            "adjusted": new_buy_threshold != _DEFAULT_THRESHOLDS["buy_threshold"],
        }
    finally:
        conn.close()


def get_calibrated_thresholds() -> Dict:
    """
    Fetches calibrated thresholds from the calibration_params table.

    Returns:
        Dict with thresholds. Falls back to defaults if the table is empty.
    """
    try:
        conn = _get_db()
        try:
            rows = conn.execute("""
                SELECT param_name, param_value
                FROM calibration_params
                WHERE calculated_at = (
                    SELECT MAX(calculated_at) FROM calibration_params
                )
            """).fetchall()

            if not rows:
                return _DEFAULT_THRESHOLDS.copy()

            thresholds = _DEFAULT_THRESHOLDS.copy()
            for r in rows:
                name = r["param_name"]
                if name in thresholds:
                    thresholds[name] = int(r["param_value"])

            return thresholds
        finally:
            conn.close()
    except Exception:
        return _DEFAULT_THRESHOLDS.copy()


def run_calibration() -> Dict:
    """
    Runs the full calibration:
    1. Calculates optimal thresholds
    2. Persists them in the calibration_params table
    3. Logs changes

    Returns:
        Dict with the calibration result
    """
    try:
        result = calculate_optimal_thresholds()

        if not result.get("sufficient_data"):
            print(f"[Calibration] {result.get('message', 'Dados insuficientes')}")
            return result

        thresholds = result["thresholds"]
        old_thresholds = get_calibrated_thresholds()

        conn = _get_db()
        try:
            now = datetime.now().isoformat()
            changes = []

            for name, value in thresholds.items():
                old_value = old_thresholds.get(name)
                changed = old_value != value

                reason = f"Calibração automática"
                if changed:
                    reason += f" (anterior: {old_value})"
                    changes.append(f"{name}: {old_value} -> {value}")

                conn.execute("""
                    INSERT INTO calibration_params (param_name, param_value, reason, calculated_at)
                    VALUES (?, ?, ?, ?)
                """, (name, float(value), reason, now))

            conn.commit()

            if changes:
                print(f"[Calibration] Thresholds ajustados: {', '.join(changes)}")
            else:
                print("[Calibration] Nenhum ajuste necessário nos thresholds")

            result["changes"] = changes
            return result
        finally:
            conn.close()
    except Exception as e:
        print(f"[Calibration] Erro durante calibração: {e}")
        return {"error": str(e), "thresholds": _DEFAULT_THRESHOLDS.copy()}
