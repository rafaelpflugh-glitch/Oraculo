from core.decision_engine import get_decision_log
from core.provider_stats import get_provider_info


# =========================
# SELF OBSERVER ENGINE
# ORÁCULO AUTO-ANÁLISE
# =========================
class SelfObserver:

    def __init__(self):

        self.anomalies = []


    # =========================
    # ANALISA DECISÕES DO SISTEMA
    # =========================
    def analyze_decisions(self):

        log = get_decision_log()

        issues = []

        for entry in log:

            decision = entry.get("decision", {})

            answer = entry.get("answer", "")

            provider = decision.get("provider")


            # =========================
            # DETECÇÃO DE PROBLEMAS
            # =========================
            if "ERROR" in answer:

                issues.append({

                    "type": "model_failure",

                    "provider": provider,

                    "question": entry.get("question")

                })


        self.anomalies = issues

        return issues


    # =========================
    # DETECTA INSTABILIDADE DE MODELO
    # =========================
    def detect_instability(self):

        hermes = get_provider_info("hermes")

        qwen = get_provider_info("qwen")

        unstable = []


        if hermes.get("errors", 0) > 3:

            unstable.append("hermes")


        if qwen.get("errors", 0) > 3:

            unstable.append("qwen")


        return unstable


    # =========================
    # AUTO-RECOMMENDATION SYSTEM
    # =========================
    def recommendations(self):

        issues = self.analyze_decisions()

        unstable = self.detect_instability()


        recs = []


        if issues:

            recs.append("Detectados erros em execução de modelos")


        if unstable:

            recs.append(f"Modelos instáveis: {unstable}")


        if not recs:

            recs.append("Sistema está estável")


        return recs


    # =========================
    # REPORT
    # =========================
    def report(self):

        return {

            "issues": self.anomalies,

            "recommendations": self.recommendations(),

            "status": "OK" if not self.anomalies else "DEGRADED"

        }


# =========================
# SINGLETON
# =========================
self_observer = SelfObserver()
