from core.consciousness_engine import (
    consciousness_engine
)


# ==================================
# INTROSPECTION ENGINE
# ==================================
class IntrospectionEngine:

    def __init__(self):

        self.last_introspection = {}

    # ==================================
    # WHO AM I
    # ==================================
    def who_am_i(self):

        state = consciousness_engine.report()

        return {

            "identity":

                state.get(
                    "identity",
                    {}
                ),

            "personality":

                state.get(
                    "personality",
                    {}
                )

        }

    # ==================================
    # WHAT AM I DOING
    # ==================================
    def current_focus(self):

        state = consciousness_engine.report()

        self_model = state.get(
            "self_model",
            {}
        )

        return self_model.get(
            "current_focus",
            []
        )

    # ==================================
    # WHAT HAVE I LEARNED
    # ==================================
    def learned(self):

        state = consciousness_engine.report()

        return state.get(
            "semantic",
            {}
        )

    # ==================================
    # WHAT ARE MY GOALS
    # ==================================
    def goals(self):

        state = consciousness_engine.report()

        return state.get(
            "goals",
            {}
        )

    # ==================================
    # LIMITATIONS
    # ==================================
    def limitations(self):

        state = consciousness_engine.report()

        self_model = state.get(
            "self_model",
            {}
        )

        return self_model.get(
            "weaknesses",
            []
        )

    # ==================================
    # COMPLETE REPORT
    # ==================================
    def report(self):

        report = {

            "who_am_i":

                self.who_am_i(),

            "current_focus":

                self.current_focus(),

            "learned":

                self.learned(),

            "goals":

                self.goals(),

            "limitations":

                self.limitations()

        }

        self.last_introspection = report

        return report


# ==================================
# SINGLETON
# ==================================
introspection_engine = (
    IntrospectionEngine()
)