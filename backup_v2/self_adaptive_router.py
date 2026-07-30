from core.provider_stats import load_stats


# =========================
# SELF ADAPTIVE ROUTER
# =========================
def adaptive_route(user_input: str):

    text = user_input.lower()

    stats = load_stats()

    # =========================
    # DEFAULT SAFE MODE
    # =========================
    if not stats:

        return "qwen"

    # =========================
    # CALCULA SCORES DINÂMICOS
    # =========================
    scores = {}

    for provider, data in stats.items():

        calls = data.get("calls", 0)
        errors = data.get("errors", 0)
        total_time = data.get("total_time", 0)

        if calls == 0:

            continue

        success_rate = (calls - errors) / calls
        avg_time = total_time / calls

        # score híbrido (qualidade + velocidade)
        score = (success_rate * 0.7) - (avg_time * 0.3)

        scores[provider] = score

    # =========================
    # CONTEXTO INTELIGENTE
    # =========================
    if any(w in text for w in ["arquitetura", "projeto", "design"]):

        return "hermes"

    if any(w in text for w in ["explique", "como funciona", "o que é"]):

        return "qwen"

    # =========================
    # MELHOR MODELO DINÂMICO
    # =========================
    if scores:

        return max(scores, key=scores.get)

    return "qwen"
