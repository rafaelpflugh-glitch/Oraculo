# core/consciousness_monitor.py

from core.consciousness_engine import (
    consciousness_engine
)

from core.metacognition_engine import (
    metacognition_engine
)


# ==================================
# CONSCIOUSNESS MONITOR
# ==================================
class ConsciousnessMonitor:

    def __init__(self):

        self.last_report = {}

    # ==================================
    # BUILD REPORT
    # ==================================
    def update(self):

        consciousness = (
            consciousness_engine.report()
        )

        metacognition = (
            metacognition_engine.report()
        )

        report = {

            # --------------------------
            # IDENTIDADE
            # --------------------------
            "identity":

                consciousness.get(
                    "identity",
                    {}
                ),

            # --------------------------
            # PERSONALIDADE
            # --------------------------
            "personality":

                consciousness.get(
                    "personality",
                    {}
                ),

            # --------------------------
            # OBJETIVOS
            # --------------------------
            "goals":

                consciousness.get(
                    "goals",
                    {}
                ),

            # --------------------------
            # EMOÇÃO
            # --------------------------
            "emotion":

                consciousness.get(
                    "emotion",
                    {}
                ),

            # --------------------------
            # RACIOCÍNIO EMOCIONAL
            # --------------------------
            "emotional_reasoning":

                consciousness.get(
                    "emotional_reasoning",
                    {}
                ),

            # --------------------------
            # DIÁLOGO INTERNO
            # --------------------------
            "internal_dialogue":

                consciousness.get(
                    "internal_dialogue",
                    {}
                ),

            # --------------------------
            # AUTO MODELO
            # --------------------------
            "self_model":

                consciousness.get(
                    "self_model",
                    {}
                ),

            # --------------------------
            # CRIATIVIDADE
            # --------------------------
            "creativity":

                consciousness.get(
                    "creativity",
                    {}
                ),

            # --------------------------
            # SABEDORIA
            # --------------------------
            "wisdom":

                consciousness.get(
                    "wisdom",
                    {}
                ),

            # --------------------------
            # FUNÇÃO EXECUTIVA
            # --------------------------
            "executive":

                consciousness.get(
                    "executive",
                    {}
                ),

            # --------------------------
            # PLANO DE LONGO PRAZO
            # --------------------------
            "long_term_plan":

                consciousness.get(
                    "long_term_plan",
                    {}
                ),

            # --------------------------
            # SAÚDE
            # --------------------------
            "health":

                consciousness.get(
                    "health",
                    {}
                ),

            # --------------------------
            # EVOLUÇÃO
            # --------------------------
            "evolution":

                consciousness.get(
                    "evolution",
                    {}
                ),

            # --------------------------
            # METACOGNIÇÃO
            # --------------------------
            "metacognition":

                metacognition

        }

        self.last_report = report

        return report

    # ==================================
    # REPORT
    # ==================================
    def report(self):

        return self.last_report


# ==================================
# SINGLETON
# ==================================
consciousness_monitor = (
    ConsciousnessMonitor()
)