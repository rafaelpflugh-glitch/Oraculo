# =====================================
# IMAGINATION ENGINE
# =====================================


class ImaginationEngine:

    def imagine(

        self,

        questions

    ):

        ideas = []

        for q in questions:

            ideas.append(

                {

                    "question": q,

                    "hypothesis":

                        "possible_future_solution"

                }

            )

        return ideas


imagination_engine = ImaginationEngine()