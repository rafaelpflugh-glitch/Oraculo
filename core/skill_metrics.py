from core.decision_trace import get_decision_history


# =========================
# PERFORMANCE TRACKER
# =========================
def calculate_skill_scores():

    history = get_decision_history(limit=200)

    scores = {}

    for h in history:

        skill = h.get("decision", {}).get("skill")

        result = h.get("result", "")

        if not skill:
            continue

        if skill not in scores:
            scores[skill] = {
                "total": 0,
                "failures": 0
            }

        scores[skill]["total"] += 1

        if "Erro" in str(result) or "not found" in str(result):
            scores[skill]["failures"] += 1

    # normaliza score
    final_scores = {}

    for skill, data in scores.items():

        total = data["total"]
        failures = data["failures"]

        success_rate = (total - failures) / total if total > 0 else 0

        final_scores[skill] = success_rate

    return final_scores
