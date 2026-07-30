# =====================================
# INTERNAL DIALOGUE ENGINE
# =====================================


class InternalDialogueEngine:

    def reflect(

        self,

        ideas

    ):

        thoughts = []

        for idea in ideas:

            thoughts.append(

                f"Talvez {idea['hypothesis']}"

            )

        return thoughts


internal_dialogue_engine = InternalDialogueEngine()