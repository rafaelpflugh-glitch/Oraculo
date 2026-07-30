from core.provider_stats import load_stats


# =========================
# FEEDBACK ANALYZER
# =========================
def analyze_system():

    stats = load_stats()

    if not stats:

        return {

            "status": "empty",
            "message": "Sem dados suficientes para análise"

        }

    report = {

        "providers": {},
        "best_provider": None,
        "fastest_provider": None

    }

    best_success = 0
    best_speed = float("inf")

    # =========================
    # ANALISA PROVIDERS
    # =========================
    for provider, data in stats.items():

        calls = data.get("calls", 0)
        errors = data.get("errors", 0)
        total_time = data.get("total_time", 0)

        success_rate = (
            (calls - errors) / calls
            if calls > 0 else 0
        )

        avg_time = (
            total_time / calls
            if calls > 0 else float("inf")
        )

        report["providers"][provider] = {

            "success_rate": success_rate,
            "avg_time": avg_time,
            "calls": calls

        }

        # =========================
        # MELHOR MODELO (ACURÁCIA)
        # =========================
        if success_rate > best_success:

            best_success = success_rate

            report["best_provider"] = provider

        # =========================
        # MAIS RÁPIDO
        # =========================
        if avg_time < best_speed:

            best_speed = avg_time

            report["fastest_provider"] = provider

    return report
