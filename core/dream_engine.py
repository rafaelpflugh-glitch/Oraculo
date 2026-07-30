# =====================================
# DREAM ENGINE
# =====================================


class DreamEngine:

    def dream(

        self,

        thoughts

    ):

        dreams = []

        for t in thoughts:

            dreams.append(

                {

                    "dream":

                        t,

                    "importance":

                        5

                }

            )

        return dreams


dream_engine = DreamEngine()