from core.self_reflection import analyze_self
from core.skill_registry import build_skill_registry


# =========================
# AUTO TUNER ENGINE
# =========================
def auto_tune_system():

    analysis = analyze_self()
    registry = build_skill_registry()

    skill_usage = analysis.get("skill_distribution", {})

    if not skill_usage:
        return {"status": "no_data"}

    # =========================
    # NORMALIZA USO
    # =========================
    total = sum(skill_usage.values())

    if total == 0:
        return {"status": "no_activity"}

    # =========================
    # AJUSTE DE PESOS
    # =========================
    for skill_name, usage in skill_usage.items():

        module = registry.get(skill_name)

        if not module:
            continue

        weight = usage / total

        setattr(module, "dynamic_weight", weight)

        # =========================
        # DESATIVA SKILL FRACA
        # =========================
        if weight < 0.05:
            setattr(module, "status", "deprecated")

        # =========================
        # FORTALECE SKILL FORTE
        # =========================
        elif weight > 0.3:
            setattr(module, "status", "core")

        else:
            setattr(module, "status", "stable")

    return {
        "status": "tuned",
        "skills": list(skill_usage.keys())
    }
