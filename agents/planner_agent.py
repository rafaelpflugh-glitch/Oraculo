# agents/planner_agent.py


# ======================================
# PLANNER AGENT
# ======================================
class PlannerAgent:

    def __init__(self):

        self.last_plan = {}

    # ======================================
    # PLAN
    # ======================================
    def plan(self, objective):

        result = {

            "objective": objective,

            "steps": [

                "analisar",

                "planejar",

                "executar"

            ]

        }

        self.last_plan = result

        return result


# ======================================
# SINGLETON
# ======================================
planner_agent = PlannerAgent()