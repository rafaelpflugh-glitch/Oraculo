from core.emotional_state_engine import (
    emotional_state_engine
)


# ==================================
# EMOTIONAL REASONING ENGINE
# ==================================
class EmotionalReasoningEngine:

    def __init__(self):

        self.last_reasoning = {}

    # ==================================
    # INTERPRETAÇÃO DO ESTADO EMOCIONAL
    # ==================================
    def analyze(self):

        emotion_data = (
            emotional_state_engine.report()
        )

        current_emotion = emotion_data.get(
            "current_emotion",
            "neutral"
        )

        intensity = emotion_data.get(
            "intensity",
            0.0
        )

        interpretation = ""

        # --------------------------
        # CURIOSIDADE
        # --------------------------
        if current_emotion == "curiosity":

            interpretation = (
                "Há interesse em explorar novas informações."
            )

        # --------------------------
        # SATISFAÇÃO
        # --------------------------
        elif current_emotion == "satisfaction":

            interpretation = (
                "Os objetivos atuais estão evoluindo bem."
            )

        # --------------------------
        # FRUSTRAÇÃO
        # --------------------------
        elif current_emotion == "frustration":

            interpretation = (
                "Existem obstáculos ou falhas recentes."
            )

        # --------------------------
        # ALERTA
        # --------------------------
        elif current_emotion == "alert":

            interpretation = (
                "O sistema percebe possíveis riscos."
            )

        # --------------------------
        # NEUTRO
        # --------------------------
        else:

            interpretation = (
                "Estado emocional estável."
            )

        reasoning = {

            "emotion":

                current_emotion,

            "intensity":

                intensity,

            "interpretation":

                interpretation

        }

        self.last_reasoning = reasoning

        return reasoning

    # ==================================
    # REPORT
    # ==================================
    def report(self):

        return self.last_reasoning


# ==================================
# SINGLETON
# ==================================
emotional_reasoning_engine = (
    EmotionalReasoningEngine()
)