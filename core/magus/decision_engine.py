# ==========================================
# MAGUS DECISION ENGINE
# MAGUS V0.2
# ==========================================


class DecisionEngine:

    def process(
        self,
        reflection
    ):

        importance = reflection.get(
            "importance",
            5
        )

        stimulus = reflection.get(
            "stimulus",
            {}
        )

        characteristics = stimulus.get(
            "characteristics",
            []
        )

        if "problem" in characteristics:

            intent = "investigate"

        elif "learning" in characteristics:

            intent = "learn"

        elif "project_related" in characteristics:

            intent = "assist_project"

        elif "question" in characteristics:

            intent = "answer"

        elif importance >= 8:

            intent = "prioritize"

        elif importance >= 5:

            intent = "consider"

        else:

            intent = "observe"

        if importance >= 8:

            urgency = "urgent"

        elif importance >= 5:

            urgency = "planned"

        else:

            urgency = "low"

        return {

            "intent": intent,

            "urgency": urgency,

            "importance": importance,

            "requires_action": (
                reflection.get(
                    "requires_action",
                    False
                )
            ),

            "reason": (
                f"Intenção '{intent}' "
                f"selecionada com importância "
                f"{importance}."
            )

        }


decision_engine = DecisionEngine()