"""
Verify Scheduler - Daemon thread that checks pending recommendations in the background.

Runs daily, processing batches of 50 recommendations per cycle.
Fetches historical prices via yfinance and updates accuracy_stats.
"""

import time
import threading
from datetime import datetime
from typing import Dict, Any


_verify_thread = None
_stop_event = threading.Event()
_start_lock = threading.Lock()

# Internal state
_last_run_time = None
_run_count = 0
_last_result = None

# Interval between cycles: 24 hours (in seconds)
_CYCLE_INTERVAL = 86400


def start_verify_scheduler(initial_delay: int = 60):
    """
    Start the verify daemon thread (idempotent).

    Args:
        initial_delay: Seconds to wait before first run (default: 60s)
    """
    global _verify_thread

    with _start_lock:
        if _verify_thread and _verify_thread.is_alive():
            return

        _stop_event.clear()

        _verify_thread = threading.Thread(
            target=_verify_loop,
            args=(initial_delay,),
            daemon=True,
            name="VerifyScheduler",
        )
        _verify_thread.start()
        print(f"[VerifyScheduler] Iniciado (delay inicial: {initial_delay}s)")


def stop_verify_scheduler():
    """Stop the verify daemon thread."""
    global _verify_thread
    _stop_event.set()
    if _verify_thread and _verify_thread.is_alive():
        _verify_thread.join(timeout=10)
    _verify_thread = None
    print("[VerifyScheduler] Parado")


def is_verify_running() -> bool:
    return _verify_thread is not None and _verify_thread.is_alive()


def get_verify_status() -> Dict[str, Any]:
    """Return verify scheduler status."""
    return {
        "verify_running": is_verify_running(),
        "verify_last_run": _last_run_time.isoformat() if _last_run_time else None,
        "verify_run_count": _run_count,
        "verify_last_result": _last_result,
        "verify_next_interval": _CYCLE_INTERVAL,
    }


def _verify_loop(initial_delay: int):
    """Main verify loop - runs in daemon thread."""
    global _last_run_time, _run_count, _last_result

    print(f"[VerifyScheduler] Aguardando {initial_delay}s antes da primeira verificação...")
    _stop_event.wait(initial_delay)

    while not _stop_event.is_set():
        try:
            print(f"[VerifyScheduler] Iniciando ciclo de verificação #{_run_count + 1}...")
            result = _run_verify_cycle()
            _last_run_time = datetime.utcnow()
            _run_count += 1
            _last_result = result
            print(f"[VerifyScheduler] Ciclo #{_run_count} completo: {result}")
        except Exception as e:
            print(f"[VerifyScheduler] Erro no ciclo: {e}")
            import traceback
            traceback.print_exc()

        print(f"[VerifyScheduler] Próximo ciclo em {_CYCLE_INTERVAL}s ({_CYCLE_INTERVAL // 3600}h)")
        _stop_event.wait(_CYCLE_INTERVAL)


def _run_verify_cycle() -> Dict:
    """
    Run one verification cycle:
    1. Check pending recommendations (batch of 50)
    2. Update accuracy_stats
    3. Run calibration on Sundays
    """
    from analysis.backtesting import verify_pending_recommendations, update_accuracy_stats

    # Step 1: Check pending recommendations
    verify_result = verify_pending_recommendations()

    total_verified = (
        verify_result.get("verified_5d", 0) +
        verify_result.get("verified_10d", 0) +
        verify_result.get("verified_20d", 0)
    )

    print(f"[VerifyScheduler] Verificadas: {verify_result.get('total_pending', 0)} pendentes, "
          f"{total_verified} atualizadas, {verify_result.get('errors', 0)} erros")

    # Step 2: Update accuracy_stats
    accuracy_result = {}
    try:
        accuracy_result = update_accuracy_stats()
        print(f"[VerifyScheduler] accuracy_stats: {accuracy_result.get('inserted', 0)} períodos inseridos")
    except Exception as e:
        print(f"[VerifyScheduler] Erro ao atualizar accuracy_stats: {e}")

    # Step 3: Weekly calibration (Sundays)
    calibration_result = {}
    try:
        if datetime.utcnow().weekday() == 6:  # Sunday
            from analysis.calibration import run_calibration
            calibration_result = run_calibration()
            print(f"[VerifyScheduler] Calibração executada: {calibration_result.get('changes', [])}")
    except Exception as e:
        print(f"[VerifyScheduler] Erro na calibração: {e}")

    return {
        "verify": verify_result,
        "accuracy": accuracy_result,
        "calibration": calibration_result,
    }
