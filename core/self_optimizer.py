import time

from core.provider_stats import (
    get_provider_info,
    register_provider_call
)


# =========================
# SELF OPTIMIZER LOOP
# =========================
def optimize_decision(
    decision: dict,
    start_time: float,
    success: bool,
    question: str = "",
    context_size: int = 0
):

    provider = decision.get(
        "provider",
        "hermes"
    )

    elapsed = time.time() - start_time

    # =========================
    # REGISTRA PERFORMANCE
    # =========================
    try:

        register_provider_call(

            provider=provider,

            elapsed_time=elapsed,

            success=success

        )

    except Exception:

        pass

    # =========================
    # ESTATÍSTICAS
    # =========================
    stats = get_provider_info(provider)

    average_time = stats.get(
        "average_time",
        1.0
    )

    success_rate = stats.get(
        "success_rate",
        1.0
    )

    # =========================
    # DETECÇÃO DE DEGRADAÇÃO
    # =========================
    degraded = False

    if elapsed > average_time * 1.8:

        degraded = True

    # =========================
    # COMPLEXIDADE SIMPLES
    # =========================
    complexity = "low"

    if len(question) > 100:

        complexity = "medium"

    if len(question) > 300:

        complexity = "high"

    # =========================
    # SUGESTÃO
    # =========================
    suggestion = None

    if degraded:

        if provider == "qwen":

            suggestion = "switch_to_hermes"

        elif provider == "hermes":

            suggestion = "switch_to_qwen"

    # =========================
    # RESULTADO FINAL
    # =========================
    return {

        "provider": provider,

        "elapsed": round(
            elapsed,
            3
        ),

        "average_time": round(
            average_time,
            3
        ),

        "success_rate": success_rate,

        "complexity": complexity,

        "context_size": context_size,

        "degraded": degraded,

        "suggestion": suggestion

    }
