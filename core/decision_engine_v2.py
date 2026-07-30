# core/decision_engine_v2.py


class DecisionEngineV2:

    def __init__(self):

        self.last_decision = None

    # =================================
    # DECIDE
    # =================================
    def decide(

        self,

        reflection

    ):

        importance = reflection[

            "importance"

        ]

        if importance >= 8:

            action = "immediate"

        elif importance >= 5:

            action = "planned"

        else:

            action = "ignore"

        self.last_decision = action

        return action

    # =================================
    # REPORT
    # =================================
    def report(self):

        return self.last_decision


decision_engine_v2 = (

    DecisionEngineV2()

)