# ==========================================
# MAGUS REFLECTION ENGINE
# ==========================================


class ReflectionEngine:

    def process(
        self,
        stimulus,
        emotion
    ):

        return {

            "stimulus": stimulus,

            "emotion": emotion,

            "importance": stimulus["priority"]

        }


reflection_engine = ReflectionEngine()