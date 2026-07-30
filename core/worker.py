import time

from core.job_queue import dequeue_job
from core.job_history import save_finished_job
from core.orchestrator import process_input


# =========================
# WORKER LOOP
# =========================
def worker_loop():

    while True:

        job = dequeue_job()

        if job is None:
            time.sleep(1)
            continue

        try:

            # =========================
            # START JOB
            # =========================
            job.start()

            # =========================
            # ORQUESTRADOR (CÉREBRO DO SISTEMA)
            # =========================
            result = process_input(job.payload)

            # =========================
            # FINALIZA JOB
            # =========================
            job.finish(result)

            # =========================
            # HISTÓRICO
            # =========================
            save_finished_job(job)

            print(f"[WORKER] {job.task_name} terminou")

        except Exception as e:

            # =========================
            # ERRO CONTROLADO
            # =========================
            job.fail(str(e))

            save_finished_job(job)

            print(f"[WORKER ERROR] {e}")
