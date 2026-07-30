from core.feedback_engine import get_all_feedback
from core.skill_registry import build_skill_registry


# =========================
# SKILL EVOLUTION ENGINE
# =========================
def evolve_skills():

    registry = build_skill_registry()
    feedback = get_all_feedback()

    # =========================
    # SCORES AGREGADOS
    # =========================
    scores = {}

    for item in feedback:

        skill = item.get("skill")
        score = item.get("score", 0)

        if skill not in scores:
            scores[skill] = []

        scores[skill].append(score)

    # =========================
    # MÉDIA POR SKILL
    # =========================
    averages = {}

    for skill, values in scores.items():

        if values:

            averages[skill] = sum(values) / len(values)

    # =========================
    # APLICA EVOLUÇÃO
    # =========================
    for name, module in registry.items():

        avg = averages.get(name, 0)

        # adiciona metadado evolutivo
        setattr(module, "performance_score", avg)

        # marca status
        if avg < 0.3:
            setattr(module, "status", "weak")

        elif avg < 0.7:
            setattr(module, "status", "stable")

        else:
            setattr(module, "status", "strong")

    return registry
