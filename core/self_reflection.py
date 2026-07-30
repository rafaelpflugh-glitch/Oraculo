from core.decision_trace import decision_log


# =========================
# SELF REFLECTION ENGINE
# =========================
def analyze_self():

    if not decision_log:
        return {
            "status": "empty",
            "message": "Sem dados para análise"
        }

    skill_count = {}
    reason_patterns = {}

    # =========================
    # ANALISA DECISÕES
    # =========================
    for entry in decision_log:

        decision = entry.get("decision")
        reason = entry.get("reason", "")

        # conta uso de skills
        if decision not in skill_count:
            skill_count[decision] = 0

        skill_count[decision] += 1

        # agrupa padrões de razão
        key = reason[:40]  # simplificação

        if key not in reason_patterns:
            reason_patterns[key] = 0

        reason_patterns[key] += 1

    # =========================
    # SKILL MAIS USADA
    # =========================
    most_used = max(skill_count.items(), key=lambda x: x[1])

    # =========================
    # RESULTADO
    # =========================
    return {

        "total_decisions": len(decision_log),

        "most_used_skill": most_used,

        "skill_distribution": skill_count,

        "reason_patterns": reason_patterns

    }
