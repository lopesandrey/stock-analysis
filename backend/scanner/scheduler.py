"""
Scanner Scheduler - Daemon thread that runs the scanner in the background.
"""

import time
import threading
from datetime import datetime
from typing import Dict, Any

from scanner.engine import run_scan_cycle, get_cycle_interval
from scanner.database import init_db


_scanner_thread = None
_stop_event = threading.Event()
_start_lock = threading.Lock()

# Internal state
_last_cycle_time = None
_cycle_count = 0
_current_interval = 600


def start_scanner(initial_delay: int = 15):
    """
    Start the scanner daemon thread (idempotent).

    Args:
        initial_delay: Seconds to wait before first scan (default: 15s)
    """
    global _scanner_thread

    with _start_lock:
        if _scanner_thread and _scanner_thread.is_alive():
            return

        _stop_event.clear()
        init_db()

        _scanner_thread = threading.Thread(
            target=_scanner_loop,
            args=(initial_delay,),
            daemon=True,
            name="OpportunityScanner",
        )
        _scanner_thread.start()
        print(f"[Scanner] Iniciado (delay inicial: {initial_delay}s)")


def stop_scanner():
    """Stop the scanner daemon thread."""
    global _scanner_thread
    _stop_event.set()
    if _scanner_thread and _scanner_thread.is_alive():
        _scanner_thread.join(timeout=10)
    _scanner_thread = None
    print("[Scanner] Parado")


def is_scanner_running() -> bool:
    return _scanner_thread is not None and _scanner_thread.is_alive()


def get_scanner_status() -> Dict[str, Any]:
    """Return scanner status for the /api/scanner/stats endpoint."""
    return {
        "scanner_running": is_scanner_running(),
        "scanner_last_cycle": _last_cycle_time.isoformat() if _last_cycle_time else None,
        "scanner_next_cycle_interval": _current_interval,
        "scanner_total_cycles": _cycle_count,
    }


def _scanner_loop(initial_delay: int):
    """Main scanner loop - runs in daemon thread."""
    global _last_cycle_time, _cycle_count, _current_interval

    print(f"[Scanner] Aguardando {initial_delay}s antes do primeiro scan...")
    _stop_event.wait(initial_delay)

    while not _stop_event.is_set():
        try:
            run_scan_cycle(batch_delay=3.0, stop_event=_stop_event)
            _last_cycle_time = datetime.utcnow()
            _cycle_count += 1
        except Exception as e:
            print(f"[Scanner] Erro no ciclo: {e}")
            import traceback
            traceback.print_exc()

        try:
            _current_interval = get_cycle_interval()
        except Exception:
            _current_interval = 600

        print(f"[Scanner] Proximo ciclo em {_current_interval}s ({_current_interval // 60}min)")
        _stop_event.wait(_current_interval)
