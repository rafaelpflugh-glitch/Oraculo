from core.agent_executor import agent_executor
from core.skill_router import skill_router
from core.tool_ecosystem import tool_ecosystem


# =====================================
# ACTION ENGINE
# =====================================
class ActionEngine:

    def process(

        self,

        decision,

        reflection

    ):

        result = agent_executor.execute(

            input_data=decision,

            context=reflection

        )

        intent = result.get(

            "intent",

            {}

        )

        skill = skill_router.select(

            intent

        )

        result["skill_used"] = skill

        # =================================

        if skill == "filesystem":

            result["tool_result"] = (

                tool_ecosystem.filesystem()

            )

            result["status"] = "executed"

        elif skill == "system_status":

            result["tool_result"] = (

                tool_ecosystem.system_status()

            )

            result["status"] = "executed"

        return result


action_engine = ActionEngine()