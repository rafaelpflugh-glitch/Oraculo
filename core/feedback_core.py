
from core.provider_stats import load_stats, save_stats


# =========================
# FEEDBACK CORE
# AUTORIDADE ÚNICA DE FEEDBACK
# =========================
class FeedbackCore:

    # =========================
    # REGISTRO DE FEEDBACK
    # =========================
    def register_feedback(
            self,
            provider: str,
            success: bool,
            latency: float):

        stats = load_stats()

        if provider not in stats:

            stats[provider] = {

                "calls": 0,
                "errors": 0,
                "total_time": 0,
                "quality_score": 0

            }

        stats[provider]["calls"] += 1
        stats[provider]["total_time"] += latency

        if success:

            stats[provider]["quality_score"] += 1

        else:

            stats[provider]["errors"] += 1
            stats[provider]["quality_score"] -= 1

        save_stats(stats)

    # =========================
    # QUALIDADE
    # =========================
    def estimate_quality(self, result: str):

        if not result:
            return False

        text = result.lower()

        errors = [

            "error",
            "exception",
            "not found",
            "[model error]",
            "[orchestrator error]"

        ]

        return not any(e in text for e in errors)

    # =========================
    # HEALTH GLOBAL
    # =========================
    def system_health(self):

        stats = load_stats()

        if not stats:

            return {

                "health_score": 1.0,
                "status": "cold_start"

            }

        total_calls = 0
        total_errors = 0

        for data in stats.values():

            total_calls += data.get(
                "calls",
                0
            )

            total_errors += data.get(
                "errors",
                0
            )

        total_calls = max(
            total_calls,
            1
        )

        health_score = (

            total_calls - total_errors

        ) / total_calls

        status = (

            "healthy"

            if health_score >= 0.9

            else "warning"

            if health_score >= 0.7

            else "degraded"

        )

        return {

            "health_score":

                round(
                    health_score,
                    3
                ),

            "status":

                status

        }

    # =========================
    # MELHOR PROVIDER
    # =========================
    def best_provider(self):

        stats = load_stats()

        best = None
        best_rate = -1

        for provider, data in stats.items():

            calls = data.get(
                "calls",
                0
            )

            if calls == 0:
                continue

            errors = data.get(
                "errors",
                0
            )

            success_rate = (

                calls - errors

            ) / calls

            if success_rate > best_rate:

                best_rate = success_rate
                best = provider

        return best

    # =========================
    # MAIS RÁPIDO
    # =========================
    def fastest_provider(self):

        stats = load_stats()

        fastest = None
        best_time = float("inf")

        for provider, data in stats.items():

            calls = data.get(
                "calls",
                0
            )

            if calls == 0:
                continue

            avg_time = (

                data.get(
                    "total_time",
                    0
                )

                / calls

            )

            if avg_time < best_time:

                best_time = avg_time
                fastest = provider

        return fastest

    # =========================
    # RELATÓRIO
    # =========================
    def report(self):

        return {

            "health":

                self.system_health(),

            "best_provider":

                self.best_provider(),

            "fastest_provider":

                self.fastest_provider()

        }


# =========================
# SINGLETON
# =========================
feedback_core = FeedbackCore()

