from core.job_history import get_finished_jobs
from core.feedback_engine import register_feedback


# =========================
# AUTO FEEDBACK ENGINE
# =========================
def auto_generate_feedback():

    jobs = get_finished_jobs()

    for job in jobs:

        # ignora jobs sem resultado
        if not job.get("result"):
            continue

        score = evaluate_job_quality(job)

        register_feedback(
            skill=job["task_name"],
            score=score
        )


# =========================
# AVALIAÇÃO AUTOMÁTICA
# =========================
def evaluate_job_quality(job: dict):

    result = str(job.get("result", "")).lower()
    payload = str(job.get("payload", "")).lower()

    score = 0.5  # base neutra

    # =========================
    # HEURÍSTICAS SIMPLES
    # =========================

    # resposta não vazia
    if len(result.strip()) > 0:
        score += 0.2

    # resposta não contém erro
    if "error" not in result:
        score += 0.2

    # resposta parece relacionada ao input
    if any(word in result for word in payload.split()):
        score += 0.1

    # penaliza erro explícito
    if "erro" in result.lower():
        score -= 0.4

    # clamp 0-1
    return max(0.0, min(1.0, score))
