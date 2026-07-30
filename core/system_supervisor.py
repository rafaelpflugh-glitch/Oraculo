from threading import Thread

from core.bootstrap import start_oraculo
from core.worker_manager import start_workers, get_worker_status
from core.learning_loop import learning_loop
from core.auto_healer import auto_healer


# =========================
# SYSTEM SUPERVISOR
# =========================
def start_supervisor():

    print("══════════════════════════════")
    print("ORÁCULO SUPERVISOR INIT")
    print("══════════════════════════════")

    # =========================
    # BOOTSTRAP CORE
    # =========================
    try:
        start_oraculo()
    except Exception as e:
        print(f"[SUPERVISOR] bootstrap error: {e}")

    # =========================
    # WORKERS
    # =========================
    try:
        start_workers()
    except Exception as e:
        print(f"[SUPERVISOR] worker error: {e}")

    # =========================
    # LEARNING LOOP
    # =========================
    Thread(
        target=learning_loop,
        daemon=True
    ).start()

    print("[SUPERVISOR] learning loop online")

    # =========================
    # AUTO HEALER
    # =========================
    Thread(
        target=auto_healer,
        daemon=True
    ).start()

    print("[SUPERVISOR] auto healer online")

    # =========================
    # STATUS FINAL
    # =========================
    status = get_worker_status()

    print(f"[SUPERVISOR] workers ativos: {status}")

    print("══════════════════════════════")
    print("ORÁCULO TOTALMENTE ONLINE")
    print("══════════════════════════════")
