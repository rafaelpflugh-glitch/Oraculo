# ==========================================
# MAGUS EMOTION ENGINE
# ==========================================


class EmotionEngine:

    def process(
        self,
        stimulus
    ):

        priority = stimulus["priority"]

        if priority >= 8:
            return "alert"

        if priority >= 6:
            return "focused"

        return "calm"


emotion_engine = EmotionEngine()