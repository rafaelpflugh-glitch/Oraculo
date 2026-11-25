# ==========================================
# MAGUS EMOTION ENGINE
# MAGUS V0.2
# ==========================================


class EmotionEngine:

    def process(
        self,
        stimulus
    ):

        priority = stimulus.get(
            "priority",
            5
        )

        characteristics = stimulus.get(
            "characteristics",
            []
        )

        if priority >= 8:

            state = "alert"

        elif priority >= 6:

            state = "focused"

        elif "problem" in characteristics:

            state = "concerned"

        elif "learning" in characteristics:

            state = "curious"

        else:

            state = "calm"

        return {

            "state": state,

            "intensity": priority,

            "reason": self._reason(
                state,
                stimulus
            )

        }

    def _reason(
        self,
        state,
        stimulus
    ):

        if state == "alert":
            return "O estímulo apresenta alta prioridade."

        if state == "focused":
            return "O estímulo merece atenção concentrada."

        if state == "concerned":
            return "O estímulo aparenta envolver um problema."

        if state == "curious":
            return "O estímulo apresenta potencial de aprendizado."

        return "O estímulo não apresenta sinais de urgência."


emotion_engine = EmotionEngine()