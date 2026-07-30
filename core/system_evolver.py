from core.provider_stats import load_stats


# =========================
# SYSTEM EVOLVER (META CAMADA)
# =========================
def evolve_system():

    stats = load_stats()

    if not stats:

        return {

            "status": "idle",
            "message": "Sem dados suficientes para evolução"

        }

    evolution_report = {

        "warnings": [],
        "recommendations": [],
        "health_score": 0.0

    }

    total_calls = 0
    total_errors = 0
    total_time = 0

    # =========================
    # ANALISA SISTEMA GLOBAL
    # =========================
    for provider, data in stats.items():

        calls = data.get("calls", 0)
        errors = data.get("errors", 0)
        time_spent = data.get("total_time", 0)

        total_calls += calls
        total_errors += errors
        total_time += time_spent

        if calls > 0:

            error_rate = errors / calls

            if error_rate > 0.3:

                evolution_report["warnings"].append(

                    f"{provider} com alta taxa de erro ({error_rate:.2f})"

                )

            if time_spent / calls > 5:

                evolution_report["warnings"].append(

                    f"{provider} muito lento"

                )

    # =========================
    # HEALTH SCORE GLOBAL
    # =========================
    if total_calls > 0:

        evolution_report["health_score"] = (
            (total_calls - total_errors) / total_calls
        )

    # =========================
    # RECOMENDAÇÕES EVOLUTIVAS
    # =========================
    if evolution_report["health_score"] < 0.7:

        evolution_report["recommendations"].append(

            "Revisar routing: possível desequilíbrio entre Qwen e Hermes"

        )

    if total_time / max(total_calls, 1) > 3:

        evolution_report["recommendations"].append(

            "Sistema lento: priorizar modelos mais rápidos em tarefas curtas"

        )

    return evolution_report
