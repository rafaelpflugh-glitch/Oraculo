# =====================================
# LONG TERM PLANNER
# =====================================


class LongTermPlanner:

    def create_goals(

        self,

        dreams

    ):

        goals = []

        for d in dreams:

            goals.append(

                {

                    "goal":

                        d["dream"],

                    "priority":

                        d["importance"]

                }

            )

        return goals


long_term_planner = LongTermPlanner()