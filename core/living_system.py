import time
from threading import Thread

from core.system_supervisor import start_supervisor
from core.auto_healer import auto_healer
from core.learning_loop import learning_loop
from core.auto_tuner import auto_tune_system
from core.auto_rewrite_engine import auto_rewrite


# =========================
# LIVING ORÁCULO SYSTEM
# =========================
def start_living_system():

    print("══════════════════════════════")
    print("ORÁCULO LIVING SYSTEM ONLINE")
    print("══════════════════════════════")

    # =========================
    # SUPERVISOR
    # =========================
    Thread(
        target=start_supervisor,
        daemon=True
    ).start()

    # =========================
    # LEARNING LOOP
    # =========================
    Thread(
        target=learning_loop,
        daemon=True
    ).start()

    # =========================
    # AUTO HEALER
    # =========================
    Thread(
        target=auto_healer,
        daemon=True
    ).start()

    # =========================
    # AUTO TUNER
    # =========================
    def tuner_loop():

        while True:

            try:
                auto_tune_system()
                auto_rewrite()

            except Exception as e:
                print(f"[LIVING SYSTEM ERROR] {e}")

            time.sleep(10)

    Thread(
        target=tuner_loop,
        daemon=True
    ).start()

    print("[LIVING SYSTEM] núcleo totalmente ativo")

    # =========================
    # LOOP DE VIDA (mantém processo vivo)
    # =========================
    while True:
        time.sleep(60)
