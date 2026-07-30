import time

from core.provider_stats import (
    get_provider_info,
    register_provider_call
)

from core.system_status import get_status


# =========================
# SELF OPTIMIZER CONTROLLED LOOP
# =========================
def optimize(question, decision, start_time, success=True):

    provider = decision.get("provider", "hermes")

    elapsed = time.time() - start_time

    stats = get_provider_info(provider)

    avg = stats.get("average_time", 1.0)

    # =========================
    # REGISTRO DE PERFORMANCE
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
    # STATUS DO SISTEMA
    # =========================
    status = get_status()

    # =========================
    # DETECÇÃO DE DEGRADAÇÃO
    # =========================
    degraded = elapsed > (avg * 1.6)

    slow_system = status.get("load", 0) > 0.7

    suggestion = None

    # =========================
    # LÓGICA DE OTIMIZAÇÃO
    # =========================
    if degraded or slow_system:

        if provider == "qwen":
            suggestion = "prefer_hermes"

        elif provider == "hermes":
            suggestion = "prefer_qwen"

    # =========================
    # RESULTADO DO LOOP
    # =========================
    return {

        "provider": provider,
        "elapsed": round(elapsed, 4),
        "degraded": degraded,
        "system_load": status.get("load"),
        "suggestion": suggestion

    }
