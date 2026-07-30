import time
from threading import Thread

from core.worker_manager import start_workers, get_worker_status
from core.learning_loop import learning_loop


# =========================
# AUTO HEALER
# =========================
def auto_healer():

    print("[HEALER] iniciado...")

    while True:

        try:

            status = get_worker_status()

            alive = status.get("alive", [])

            # =========================
            # DETECTA FALHAS
            # =========================
            if not all(alive):

                print("[HEALER] falha detectada nos workers")

                # =========================
                # REINICIA WORKERS
                # =========================
                start_workers()

                print("[HEALER] workers reiniciados")

        except Exception as e:

            print(f"[HEALER ERROR] {e}")

        time.sleep(5)
