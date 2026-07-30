from core.system_evolver import evolve_system
from core.provider_stats import load_stats
from core.self_adaptive_router import adaptive_route


# =========================
# SUPERVISOR LAYER (META CÉREBRO)
# =========================
def supervise_system(task: str, agent_results: dict):

    stats = load_stats()
    evolution = evolve_system()

    report = {

        "task": task,
        "alerts": [],
        "recommendations": [],
        "system_state": "healthy"

    }

    # =========================
    # 1. DETECÇÃO DE INSTABILIDADE
    # =========================
    for provider, data in stats.items():

        error_rate = 0
        if data.get("calls", 0) > 0:

            error_rate = data["errors"] / data["calls"]

        if error_rate > 0.4:

            report["alerts"].append(

                f"Alto erro detectado em {provider}"

            )

            report["system_state"] = "unstable"

    # =========================
    # 2. COERÊNCIA ENTRE AGENTES
    # =========================
    providers_used = {

        r.get("provider")

        for r in agent_results

        if isinstance(r, dict)

    }

    if len(providers_used) > 1:

        report["recommendations"].append(

            "Sistema usando múltiplos modelos — manter diversidade controlada"

        )

    # =========================
    # 3. AJUSTE DINÂMICO GLOBAL
    # =========================
    best_provider = adaptive_route(task)

    report["recommended_provider"] = best_provider

    # =========================
    # 4. INTEGRAÇÃO COM EVOLUÇÃO
    # =========================
    report["system_evolution"] = evolution

    return report
