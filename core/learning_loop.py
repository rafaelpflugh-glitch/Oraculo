import time

from core.job_history import get_finished_jobs
from core.auto_feedback import auto_generate_feedback
from core.skill_evolver import evolve_skills


# =========================
# LOOP DE APRENDIZADO CONTÍNUO
# =========================
def learning_loop(interval: int = 10):

    print("[LEARNING LOOP] iniciado...")

    while True:

        try:

            # =========================
            # 1. FEEDBACK AUTOMÁTICO
            # =========================
            auto_generate_feedback()

            # =========================
            # 2. EVOLUÇÃO DE SKILLS
            # =========================
            evolve_skills()

            # =========================
            # 3. ESTATÍSTICAS
            # =========================
            jobs = get_finished_jobs()

            print(f"[LEARNING LOOP] jobs analisados: {len(jobs)}")

        except Exception as e:

            print(f"[LEARNING LOOP ERROR] {e}")

        time.sleep(interval)
