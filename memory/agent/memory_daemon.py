import time
from memory.agent.memory_organizer import organize_memory_cycle


# =========================
# MEMORY LOOP CONTÍNUO
# =========================
def memory_daemon(interval: int = 30):

    """
    Loop vivo da memória do ORÁCULO.
    """

    print("[MEMORY DAEMON] iniciado")

    while True:

        try:

            result = organize_memory_cycle()

            print(
                f"[MEMORY] clusters={result['clusters']} "
                f"cleaned={result['cleaned']} "
                f"remaining={result['remaining']}"
            )

        except Exception as e:

            print(f"[MEMORY ERROR] {e}")

        time.sleep(interval)
