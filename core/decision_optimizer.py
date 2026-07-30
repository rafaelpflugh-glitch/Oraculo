from core.skill_metrics import calculate_skill_scores


# =========================
# DECISION OPTIMIZER
# =========================
def get_best_skill_fallback():

    scores = calculate_skill_scores()

    if not scores:
        return "terminal"

    # escolhe skill mais confiável
    best = max(scores.items(), key=lambda x: x[1])[0]

    return best


def adjust_decision(decision: dict):

    scores = calculate_skill_scores()

    skill = decision.get("skill")

    if skill not in scores:

        decision["adjusted"] = True
        decision["skill"] = get_best_skill_fallback()
        decision["reason"] += " | fallback otimizado aplicado"

    elif scores[skill] < 0.3:

        decision["adjusted"] = True
        decision["skill"] = get_best_skill_fallback()
        decision["reason"] += " | skill de baixa performance evitada"

    return decision
