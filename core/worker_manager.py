from threading import Thread

from core.worker import worker_loop


# =========================
# WORKER MANAGER
# =========================
workers = []


# =========================
# START WORKERS
# =========================
def start_workers(count=3):

    global workers

    workers = []

    for i in range(count):

        thread = Thread(

            target=worker_loop,

            daemon=True

        )

        thread.start()

        workers.append(thread)

        print(

            f"[WORKER MANAGER] Worker {i+1} iniciado"

        )


# =========================
# STATUS
# =========================
def get_worker_status():

    return {

        "workers": len(workers),

        "alive": [

            w.is_alive()

            for w in workers

        ]

    }
