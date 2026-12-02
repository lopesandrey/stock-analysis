"""
Scanner Engine - Scan engine with tier rotation.

Tier 1: 25 IBOV stocks (every cycle)
Tier 2: 10 from top 50 volume (rotation)
Tier 3: 5 random (discovery)
"""

import random
import time
import traceback
from datetime import datetime
from threading import Event
from typing import List, Optional

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.constants import IBOV_STOCKS
from services.data_service import get_stock_data, get_top_stocks_by_volume
from scanner.analyzer import analyze_for_opportunities
from scanner.database import (
    save_opportunities,
    expire_old_opportunities,
    get_scan_state,
    save_scan_state,
)


def get_cycle_interval() -> int:
    """
    Return adaptive scan interval based on market hours (BRT = UTC-3).

    - Weekday 10h-18h (pregao): 600s (10min)
    - Weekday 08h-10h or 18h-20h: 900s (15min)
    - Weekday outside hours: 3600s (1h)
    - Weekend: 7200s (2h)
    """
    from datetime import timezone, timedelta
    now_utc = datetime.now(timezone.utc)
    brt = timezone(timedelta(hours=-3))
    now_brt = now_utc.astimezone(brt)
    weekday = now_brt.weekday()  # 0=Mon, 6=Sun
    hour = now_brt.hour

    if weekday >= 5:  # Saturday/Sunday
        return 7200

    if 10 <= hour < 18:
        return 600
    if (8 <= hour < 10) or (18 <= hour < 20):
        return 900
    return 3600


def run_scan_cycle(
    batch_delay: float = 3.0,
    stop_event: Optional[Event] = None,
):
    """
    Run a full scan cycle across all tiers.

    Args:
        batch_delay: Seconds between individual stock scans (rate limit)
        stop_event: Threading event to signal stop
    """
    cycle_start = time.time()
    total_opportunities = 0

    print(f"\n[Scanner] Iniciando ciclo de scan - {datetime.now().strftime('%H:%M:%S')}")

    # Expire old opportunities first
    expire_old_opportunities(max_age_hours=48)

    # ---- Tier 1: IBOV Stocks (all 25) ----
    print(f"[Scanner] Tier 1: {len(IBOV_STOCKS)} ações IBOV")
    t1_opps = _scan_batch(IBOV_STOCKS, "TIER_1", batch_delay, stop_event)
    total_opportunities += t1_opps

    if stop_event and stop_event.is_set():
        return

    # ---- Tier 2: 10 from top 50 volume (rotating) ----
    try:
        top_stocks, _ = get_top_stocks_by_volume(limit=50, offset=0)
        tier2_symbols = [
            s.get("ticker", s.get("stock", ""))
            for s in top_stocks
            if s.get("ticker", s.get("stock", "")) not in IBOV_STOCKS
        ][:50]

        # Rotate through tier 2
        offset_str = get_scan_state("tier2_offset") or "0"
        offset = int(offset_str)
        if offset >= len(tier2_symbols):
            offset = 0

        batch = tier2_symbols[offset:offset + 10]
        if len(batch) < 10 and tier2_symbols:
            batch += tier2_symbols[:10 - len(batch)]

        save_scan_state("tier2_offset", str((offset + 10) % max(1, len(tier2_symbols))))

        print(f"[Scanner] Tier 2: {len(batch)} ações volume (offset {offset})")
        t2_opps = _scan_batch(batch, "TIER_2", batch_delay, stop_event)
        total_opportunities += t2_opps
    except Exception as e:
        print(f"[Scanner] Erro no Tier 2: {e}")

    if stop_event and stop_event.is_set():
        return

    # ---- Tier 3: 5 random (discovery) ----
    try:
        all_stocks, _ = get_top_stocks_by_volume(limit=200, offset=0)
        all_symbols = [
            s.get("ticker", s.get("stock", ""))
            for s in all_stocks
            if s.get("ticker", s.get("stock", "")) not in IBOV_STOCKS
        ]
        tier3_symbols = random.sample(all_symbols, min(5, len(all_symbols))) if all_symbols else []

        print(f"[Scanner] Tier 3: {len(tier3_symbols)} ações random")
        t3_opps = _scan_batch(tier3_symbols, "TIER_3", batch_delay, stop_event)
        total_opportunities += t3_opps
    except Exception as e:
        print(f"[Scanner] Erro no Tier 3: {e}")

    elapsed = time.time() - cycle_start
    save_scan_state("last_scan_time", datetime.utcnow().isoformat())
    save_scan_state("last_scan_opportunities", str(total_opportunities))
    print(f"[Scanner] Ciclo completo: {total_opportunities} oportunidades em {elapsed:.0f}s")


def _scan_batch(
    symbols: List[str],
    tier: str,
    batch_delay: float = 3.0,
    stop_event: Optional[Event] = None,
) -> int:
    """Scan a batch of symbols and save detected opportunities."""
    total = 0

    for symbol in symbols:
        if stop_event and stop_event.is_set():
            break

        if not symbol:
            continue

        try:
            stock_data = get_stock_data(symbol, "1d")
            if not stock_data:
                continue

            opportunities = analyze_for_opportunities(symbol, stock_data, tier)
            if opportunities:
                save_opportunities(opportunities)
                total += len(opportunities)
                print(f"  [Scanner] {symbol}: {len(opportunities)} oportunidade(s) detectada(s)")
        except Exception as e:
            print(f"  [Scanner] Erro ao analisar {symbol}: {e}")

        # Rate limit delay
        if batch_delay > 0:
            time.sleep(batch_delay)

    return total
