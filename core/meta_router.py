from core.self_reflection import analyze_self
from core.decision_trace import log_decision


# =========================
# META ROUTER ENGINE
# =========================
def meta_route(user_message: str, available_strategies: dict):

    analysis = analyze_self()

    skill_usage = analysis.get("skill_distribution", {})

    # =========================
    # ESTRATÉGIA BASE
    # =========================
    strategy = "balanced"

    if skill_usage:

        most_used = max(skill_usage.items(), key=lambda x: x[1])[0]

        # =========================
        # SE SISTEMA ESTÁ MUITO CONCENTRADO
        # =========================
        if skill_usage.get(most_used, 0) > 0.5:

            strategy = "exploration"

        # =========================
        # SE SISTEMA ESTÁ MUITO FRACO OU INESTÁVEL
        # =========================
        elif skill_usage.get(most_used, 0) < 0.2:

            strategy = "stabilization"

    # =========================
    # LOG DA DECISÃO META
    # =========================
    log_decision(
        user_message,
        f"META_STRATEGY:{strategy}",
        "Meta-router selecionou estratégia global de execução"
    )

    return strategy
