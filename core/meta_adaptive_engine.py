from core.self_observer import self_observer

from core.provider_stats import (
    get_provider_info
)


# =========================
# META ADAPTIVE ENGINE
# =========================
class MetaAdaptiveEngine:

    def __init__(self):

        self.adjustments = []

    # =========================
    # ANALISA SISTEMA
    # =========================
    def analyze_system(self):

        report = self_observer.report()

        unstable = report.get(

            "recommendations",

            []

        )

        return unstable

    # =========================
    # AJUSTE DE PROVIDERS
    # =========================
    def adjust_provider_strategy(

            self,

            input_text: str):

        hermes = get_provider_info(

            "hermes"

        )

        qwen = get_provider_info(

            "qwen"

        )

        if hermes.get(

                "errors",

                0) > 5:

            return "qwen"

        if qwen.get(

                "average_time",

                999) < hermes.get(

                "average_time",

                999):

            return "qwen"

        return "hermes"

    # =========================
    # CORREÇÃO AUTOMÁTICA
    # =========================
    def correct_decision(

            self,

            decision,

            answer):

        if "ERROR" in answer:

            self.adjustments.append(

                {

                    "type": "error_correction",

                    "original": decision,

                    "action": "fallback_applied"

                }

            )

            return {

                **decision,

                "provider": "qwen"

            }

        return decision

    # =========================
    # EVOLUTION SUGGESTIONS
    # =========================
    def evolution_suggestions(self):

        issues = self.analyze_system()

        suggestions = []

        for item in issues:

            suggestions.append(

                item["suggestion"]

            )

        if not suggestions:

            suggestions.append(

                "Sistema estável"

            )

        return suggestions

    # =========================
    # REPORT
    # =========================
    def report(self):

        return {

            "adjustments": self.adjustments,

            "suggestions": self.evolution_suggestions(),

            "status": "META-OK"

        }


# =========================
# SINGLETON
# =========================
meta_engine = MetaAdaptiveEngine()
