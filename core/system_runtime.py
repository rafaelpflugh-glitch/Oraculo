from threading import Thread

from core.bootstrap import start_oraculo
from core.learning_loop import learning_loop
from core.worker_manager import start_workers


# =========================
# RUNTIME ORÁCULO
# =========================
def start_system():

    print("[SYSTEM] Iniciando ORÁCULO completo...")

    # =========================
    # CORE BOOT
    # =========================
    start_oraculo()

    # =========================
    # LEARNING LOOP (CÉREBRO)
    # =========================
    Thread(
        target=learning_loop,
        daemon=True
    ).start()

    print("[SYSTEM] Learning loop ativo")

    # =========================
    # WORKERS (EXECUÇÃO)
    # =========================
    start_workers()

    print("[SYSTEM] Workers ativos")

    print("[SYSTEM] ORÁCULO ONLINE — SISTEMA VIVO")
