import threading

from ui.dashboard import start_dashboard
from ui.hotkeys import start_hotkeys

from core.central_loop import central_loop
from memory.agent.memory_daemon import memory_daemon
from core.learning_loop import learning_loop
from core.worker_manager import start_workers


# ====================================
# BOOT
# ====================================
def boot():

    print("\n====================")
    print("ORÁCULO INICIANDO")
    print("====================\n")

    # -----------------------
    # HOTKEYS
    # -----------------------
    threading.Thread(
        target=start_hotkeys,
        daemon=True
    ).start()

    # -----------------------
    # WORKERS
    # -----------------------
    threading.Thread(
        target=start_workers,
        daemon=True
    ).start()

    # -----------------------
    # MEMORY DAEMON
    # -----------------------
    threading.Thread(
        target=memory_daemon,
        daemon=True
    ).start()

    # -----------------------
    # LEARNING LOOP
    # -----------------------
    threading.Thread(
        target=learning_loop,
        daemon=True
    ).start()

    # -----------------------
    # CENTRAL LOOP
    # -----------------------
    threading.Thread(
        target=central_loop.run,
        daemon=True
    ).start()

    # -----------------------
    # DASHBOARD
    # -----------------------
    start_dashboard()


# ====================================
# MAIN
# ====================================
if __name__ == "__main__":

    boot()