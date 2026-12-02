"""
Scanner Database - SQLite persistence + ranking inteligente.
"""

import json
import sqlite3
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional


DB_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "scanner.db")


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = _get_conn()
    try:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS opportunities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                name TEXT,
                sector TEXT,
                opportunity_type TEXT NOT NULL,
                tier TEXT,
                price REAL,
                score INTEGER,
                urgency TEXT DEFAULT 'MEDIUM',
                confidence REAL DEFAULT 0.5,
                title TEXT,
                description TEXT,
                key_levels TEXT,
                signals TEXT,
                expires_at TEXT,
                detected_at TEXT NOT NULL,
                dismissed INTEGER DEFAULT 0,
                clicked INTEGER DEFAULT 0,
                backtesting_accuracy REAL,
                historical_win_rate REAL
            );

            CREATE TABLE IF NOT EXISTS scanner_state (
                key TEXT PRIMARY KEY,
                value TEXT,
                updated_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS opportunity_type_performance (
                opportunity_type TEXT PRIMARY KEY,
                total_detected INTEGER DEFAULT 0,
                total_clicked INTEGER DEFAULT 0,
                total_correct INTEGER DEFAULT 0,
                avg_return_5d REAL,
                avg_return_10d REAL,
                last_updated TEXT
            );

            CREATE INDEX IF NOT EXISTS idx_opp_symbol ON opportunities(symbol);
            CREATE INDEX IF NOT EXISTS idx_opp_type ON opportunities(opportunity_type);
            CREATE INDEX IF NOT EXISTS idx_opp_detected ON opportunities(detected_at);
            CREATE INDEX IF NOT EXISTS idx_opp_dismissed ON opportunities(dismissed);
        """)

        # Migration: add validation columns if missing
        existing_cols = {
            row[1] for row in conn.execute("PRAGMA table_info(opportunities)").fetchall()
        }
        migration_cols = [
            ("system_validation_score", "INTEGER"),
            ("system_validation_status", "TEXT DEFAULT 'PENDING'"),
            ("system_validation_summary", "TEXT"),
            ("system_validation_checks", "TEXT"),
        ]
        for col_name, col_type in migration_cols:
            if col_name not in existing_cols:
                conn.execute(f"ALTER TABLE opportunities ADD COLUMN {col_name} {col_type}")

        conn.commit()
    finally:
        conn.close()


def save_opportunities(opportunities: List[Dict]) -> List[int]:
    """Save opportunities with dedup (1 per symbol with 4h cooldown). Returns list of inserted IDs."""
    if not opportunities:
        return []

    conn = _get_conn()
    inserted_ids = []
    try:
        cooldown = (datetime.utcnow() - timedelta(hours=4)).isoformat()

        for opp in opportunities:
            # Only 1 active opportunity per symbol (keep best)
            existing = conn.execute(
                """SELECT id, score FROM opportunities
                   WHERE symbol = ? AND detected_at > ?
                   AND dismissed = 0""",
                (opp["symbol"], cooldown),
            ).fetchone()

            if existing:
                # Only replace if new score is significantly better
                if opp.get("score", 0) <= (existing["score"] or 0) + 5:
                    continue
                # Dismiss old one to replace
                conn.execute("UPDATE opportunities SET dismissed = 1 WHERE id = ?", (existing["id"],))

            expires_at = None
            if opp.get("expires_in_hours"):
                expires_at = (
                    datetime.utcnow() + timedelta(hours=opp["expires_in_hours"])
                ).isoformat()

            cursor = conn.execute(
                """INSERT INTO opportunities
                   (symbol, name, sector, opportunity_type, tier, price, score,
                    urgency, confidence, title, description, key_levels, signals,
                    expires_at, detected_at, backtesting_accuracy, historical_win_rate,
                    system_validation_score, system_validation_status,
                    system_validation_summary, system_validation_checks)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    str(opp["symbol"]),
                    str(opp.get("name") or ""),
                    str(opp.get("sector") or ""),
                    str(opp["opportunity_type"]),
                    str(opp.get("tier") or ""),
                    float(opp.get("price") or 0),
                    int(opp.get("score") or 50),
                    str(opp.get("urgency") or "MEDIUM"),
                    float(opp.get("confidence") or 0.5),
                    str(opp.get("title") or ""),
                    str(opp.get("description") or ""),
                    json.dumps(opp.get("key_levels")) if opp.get("key_levels") else None,
                    json.dumps(opp.get("signals")) if opp.get("signals") else None,
                    expires_at,
                    datetime.utcnow().isoformat(),
                    float(opp["backtesting_accuracy"]) if opp.get("backtesting_accuracy") is not None else None,
                    float(opp["historical_win_rate"]) if opp.get("historical_win_rate") is not None else None,
                    opp.get("system_validation_score"),
                    opp.get("system_validation_status", "PENDING"),
                    opp.get("system_validation_summary"),
                    opp.get("system_validation_checks"),
                ),
            )
            inserted_ids.append(cursor.lastrowid)

        conn.commit()
    finally:
        conn.close()

    return inserted_ids


def get_active_opportunities_ranked(
    limit: int = 20,
    opportunity_type: Optional[str] = None,
    sector: Optional[str] = None,
    min_score: Optional[int] = None,
) -> List[Dict]:
    """Get active opportunities ranked by effective_score."""
    conn = _get_conn()
    try:
        now = datetime.utcnow().isoformat()

        query = """
            SELECT o.*,
                   p.total_correct, p.total_detected as perf_total,
                   p.avg_return_5d, p.avg_return_10d
            FROM opportunities o
            LEFT JOIN opportunity_type_performance p
                ON o.opportunity_type = p.opportunity_type
            WHERE o.dismissed = 0
              AND (o.expires_at IS NULL OR o.expires_at > ?)
              AND o.detected_at > ?
        """
        params: list = [now, (datetime.utcnow() - timedelta(hours=48)).isoformat()]

        if opportunity_type:
            query += " AND o.opportunity_type = ?"
            params.append(opportunity_type)
        if sector:
            query += " AND o.sector = ?"
            params.append(sector)
        if min_score:
            query += " AND o.score >= ?"
            params.append(min_score)

        query += " ORDER BY o.detected_at DESC LIMIT ?"
        params.append(limit * 3)  # fetch more to re-rank

        rows = conn.execute(query, params).fetchall()

        results = []
        for row in rows:
            r = dict(row)

            # Calculate effective_score
            raw_score = float(r.get("score") or 50)
            confidence = float(r.get("confidence") or 0.5)

            # Accuracy modifier from performance
            accuracy_modifier = 0.0
            perf_total = int(r.get("perf_total") or 0)
            total_correct = int(r.get("total_correct") or 0)
            if perf_total >= 5:
                win_rate = total_correct / perf_total
                accuracy_modifier = max(-0.3, min(0.3, (win_rate - 0.5) * 1.5))

            # Urgency weight
            urgency_weights = {"HIGH": 1.3, "MEDIUM": 1.0, "LOW": 0.7}
            urgency_weight = urgency_weights.get(r.get("urgency", "MEDIUM"), 1.0)

            effective_score = raw_score * (1 + accuracy_modifier) * urgency_weight * confidence

            r["effective_score"] = round(effective_score, 1)
            r["accuracy_modifier"] = round(accuracy_modifier, 2)

            # Parse JSON fields
            if r.get("key_levels"):
                try:
                    r["key_levels"] = json.loads(r["key_levels"])
                except (json.JSONDecodeError, TypeError):
                    r["key_levels"] = None
            if r.get("signals"):
                try:
                    r["signals"] = json.loads(r["signals"])
                except (json.JSONDecodeError, TypeError):
                    r["signals"] = []
            if r.get("system_validation_checks"):
                try:
                    r["system_validation_checks"] = json.loads(r["system_validation_checks"])
                except (json.JSONDecodeError, TypeError):
                    r["system_validation_checks"] = []

            # Clean up join fields
            for k in ("perf_total", "total_correct"):
                r.pop(k, None)

            results.append(r)

        # Sort by effective_score to pick best per symbol during dedup
        results.sort(key=lambda x: x["effective_score"], reverse=True)

        # Deduplicate: keep only the best opportunity per symbol
        seen_symbols = set()
        deduped = []
        for r in results:
            sym = r.get("symbol")
            if sym not in seen_symbols:
                seen_symbols.add(sym)
                deduped.append(r)

        # Final sort: most recent first
        deduped.sort(key=lambda x: x.get("detected_at", ""), reverse=True)

        return deduped[:limit]

    finally:
        conn.close()


def dismiss_opportunity(opp_id: int):
    conn = _get_conn()
    try:
        conn.execute("UPDATE opportunities SET dismissed = 1 WHERE id = ?", (opp_id,))
        conn.commit()
    finally:
        conn.close()


def mark_clicked(opp_id: int):
    conn = _get_conn()
    try:
        conn.execute("UPDATE opportunities SET clicked = 1 WHERE id = ?", (opp_id,))

        # Also update type performance click count
        row = conn.execute(
            "SELECT opportunity_type FROM opportunities WHERE id = ?", (opp_id,)
        ).fetchone()
        if row:
            conn.execute(
                """INSERT INTO opportunity_type_performance (opportunity_type, total_clicked, last_updated)
                   VALUES (?, 1, datetime('now'))
                   ON CONFLICT(opportunity_type)
                   DO UPDATE SET total_clicked = total_clicked + 1, last_updated = datetime('now')""",
                (row["opportunity_type"],),
            )

        conn.commit()
    finally:
        conn.close()


def expire_old_opportunities(max_age_hours: int = 48):
    """Remove expired and old opportunities."""
    conn = _get_conn()
    try:
        cutoff = (datetime.utcnow() - timedelta(hours=max_age_hours)).isoformat()
        now = datetime.utcnow().isoformat()

        conn.execute(
            "DELETE FROM opportunities WHERE detected_at < ? OR (expires_at IS NOT NULL AND expires_at < ?)",
            (cutoff, now),
        )
        conn.commit()
    finally:
        conn.close()


def get_scan_state(key: str) -> Optional[str]:
    conn = _get_conn()
    try:
        row = conn.execute("SELECT value FROM scanner_state WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else None
    finally:
        conn.close()


def save_scan_state(key: str, value: str):
    conn = _get_conn()
    try:
        conn.execute(
            """INSERT INTO scanner_state (key, value, updated_at)
               VALUES (?, ?, datetime('now'))
               ON CONFLICT(key) DO UPDATE SET value = ?, updated_at = datetime('now')""",
            (key, value, value),
        )
        conn.commit()
    finally:
        conn.close()


def get_type_performance() -> Dict[str, Dict]:
    conn = _get_conn()
    try:
        rows = conn.execute("SELECT * FROM opportunity_type_performance").fetchall()
        return {row["opportunity_type"]: dict(row) for row in rows}
    finally:
        conn.close()


def update_type_performance(opportunity_type: str, detected: int = 1, correct: int = 0):
    conn = _get_conn()
    try:
        conn.execute(
            """INSERT INTO opportunity_type_performance
               (opportunity_type, total_detected, total_correct, last_updated)
               VALUES (?, ?, ?, datetime('now'))
               ON CONFLICT(opportunity_type)
               DO UPDATE SET
                   total_detected = total_detected + ?,
                   total_correct = total_correct + ?,
                   last_updated = datetime('now')""",
            (opportunity_type, detected, correct, detected, correct),
        )
        conn.commit()
    finally:
        conn.close()


def get_scanner_stats() -> Dict:
    """Get scanner statistics."""
    conn = _get_conn()
    try:
        now = datetime.utcnow().isoformat()

        total = conn.execute(
            "SELECT COUNT(*) as c FROM opportunities WHERE dismissed = 0 AND (expires_at IS NULL OR expires_at > ?)",
            (now,),
        ).fetchone()["c"]

        by_type = conn.execute(
            """SELECT opportunity_type, COUNT(*) as c FROM opportunities
               WHERE dismissed = 0 AND (expires_at IS NULL OR expires_at > ?)
               GROUP BY opportunity_type""",
            (now,),
        ).fetchall()

        last_scan = get_scan_state("last_scan_time")

        performance = get_type_performance()

        return {
            "total_active": total,
            "by_type": {row["opportunity_type"]: row["c"] for row in by_type},
            "last_scan": last_scan,
            "type_performance": {k: dict(v) for k, v in performance.items()},
        }
    finally:
        conn.close()


# Initialize DB on import
init_db()
