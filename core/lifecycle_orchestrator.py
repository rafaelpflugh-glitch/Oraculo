from core.self_observer import self_observer
from core.meta_adaptive_engine import meta_engine
from core.learning_engine import learning_engine
from core.self_rewriter import self_rewriter
from core.architecture_versioning import architecture_versioning


# =========================
# ORÁCULO LIFECYCLE ORCHESTRATOR
# SISTEMA CENTRAL DE EVOLUÇÃO
# =========================
class LifecycleOrchestrator:

    def __init__(self):

        self.last_cycle_report = None


    # =========================
    # EXECUTA CICLO COMPLETO DO SISTEMA
    # =========================
    def run_cycle(self, input_text: str, model_answer: str):

        report = {


            # =========================
            # OBSERVAÇÃO DO SISTEMA
            # =========================
            "observer": self_observer.report(),


            # =========================
            # META ADAPTATION
            # =========================
            "meta": meta_engine.report(),


            # =========================
            # LEARNING PATTERNS
            # =========================
            "learning": learning_engine.suggest_skills(),


            # =========================
            # SELF REWRITE SUGGESTIONS
            # =========================
            "rewriter": self_rewriter.generate_rewrite_suggestions(),


            # =========================
            # VERSION SYSTEM STATE
            # =========================
            "versioning": architecture_versioning.current_version

        }


        self.last_cycle_report = report

        return report


    # =========================
    # GERAR FEEDBACK DO SISTEMA
    # =========================
    def feedback(self):

        if not self.last_cycle_report:

            return "Nenhum ciclo executado ainda."


        issues = self.last_cycle_report["observer"].get("issues", [])

        if issues:

            return {

                "status": "ATTENTION",

                "message": "Sistema detectou problemas e recomenda revisão",

                "details": issues

            }


        return {

            "status": "OK",

            "message": "Sistema estável e evoluindo corretamente"

        }


    # =========================
    # SUGESTÃO DE FUTURO
    # =========================
    def future_projection(self):

        return {

            "next_improvements": [

                "otimizar THINK ENGINE prompts",

                "reduzir latência de modelo",

                "centralizar decisão no META ENGINE",

                "expandir skill auto-generation"

            ],

            "risk_level": "LOW"

        }


# =========================
# SINGLETON
# =========================
lifecycle_orchestrator = LifecycleOrchestrator()
