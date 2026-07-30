import time
from typing import Any, Dict

from core.skill_engine import skill_engine
from core.governor_layer import governor
from core.intent_engine import classify_intent
from core.context_engine import context_engine
from core.tool_ecosystem import tool_ecosystem
from core.llm import llm
from core.self_model_engine import self_model_engine
from core.executive_function_engine import executive_function_engine
from core.consciousness_engine import consciousness_engine

from memory.memory_engine import memory_engine


class AgentExecutor:

    def __init__(self):

        self.execution_log = []
        self.last_intent = None
        self.last_action = None

    # ==================================
    # MAIN LOOP
    # ==================================
    def execute(
        self,
        input_data: Dict[str, Any],
        context=None,
        **kwargs
    ):

        start = time.time()

        try:

            # ==================================
            # CONTEXT
            # ==================================
            context = context_engine.build(input_data)

            # ==================================
            # INTENT
            # ==================================
            intent = classify_intent(
                input_data=input_data,
                context=context
            )

            self.last_intent = intent

            # ==================================
            # GOVERNOR
            # ==================================
            gov = governor.evaluate(
                intent,
                context
            )

            if not gov.get("allowed", True):
                return self._deny(gov)

            # ==================================
            # STRATEGIC
            # ==================================
            strategic = (
                consciousness_engine
                .strategic_layer(context)
            )

            # ==================================
            # TOOLS
            # ==================================
            tools = (
                tool_ecosystem.resolve_tools(
                    intent=intent,
                    skill=None,
                    context=context
                )
            )

            # ==================================
            # TACTICAL
            # ==================================
            tactical = (
                consciousness_engine
                .tactical_layer(
                    intent,
                    tools
                )
            )

            # ==================================
            # PLAN
            # ==================================
            plan = (
                executive_function_engine.plan(
                    intent=intent,
                    skill=None,
                    tools=tools,
                    context=context
                )
            )

            # ==================================
            # OPERATIONAL
            # ==================================
            operational = (
                consciousness_engine
                .operational_layer(plan)
            )

            if operational is None:
                operational = {
                    "steps": []
                }

            # ==================================
            # EXECUTION
            # ==================================
            result = self._run_execution(
                operational,
                context
            )

            self.last_action = result

            # ==================================
            # UPDATE CONSCIOUSNESS
            # ==================================
            consciousness_engine.update_state(
                intent,
                result
            )

            # ==================================
            # MEMORY
            # ==================================
            memory_engine.store_interaction(
                input_data=input_data,
                intent=intent,
                result=result
            )

            # ==================================
            # SELF MODEL
            # ==================================
            self_model_engine.update(
                intent=intent,
                result=result,
                strategic_state=strategic,
                tactical_state=tactical
            )

            # ==================================
            # LOG
            # ==================================
            execution_time = (
                time.time() - start
            )

            self.execution_log.append({

                "intent": intent,
                "strategic": strategic,
                "tactical": tactical,
                "result": result,
                "execution_time": execution_time
            })

            return {

                "result": result,
                "strategic": strategic,
                "tactical": tactical,
                "operational": operational,
                "execution_time": execution_time
            }

        except Exception as e:

            return {

                "status": "execution_error",
                "error": str(e)
            }

    # ==================================
    # EXECUTION CORE
    # ==================================
    def _run_execution(
        self,
        operational,
        context
    ):

        results = []

        steps = operational.get(
            "steps",
            []
        )

        for step in steps:

            step_type = step.get(
                "type"
            )

            try:

                # TOOL
                if step_type == "tool":

                    results.append(
                        tool_ecosystem.execute(
                            step.get("tool"),
                            step.get(
                                "args",
                                {}
                            )
                        )
                    )

                # LLM
                elif step_type == "llm":

                    results.append(
                        llm.generate(
                            prompt=step.get(
                                "prompt"
                            ),
                            context=context
                        )
                    )

                # SKILL
                elif step_type == "skill":

                    results.append(
                        skill_engine.run(
                            skill_name=step.get(
                                "skill"
                            ),
                            input_data=context
                        )
                    )

            except Exception as e:

                results.append({

                    "status":
                        "step_error",

                    "error":
                        str(e),

                    "step":
                        step
                })

        return {

            "status":
                "executed"
                if results
                else "idle",

            "results":
                results
        }

    # ==================================
    # DENY FLOW
    # ==================================
    def _deny(
        self,
        gov
    ):

        return {

            "status":
                "blocked",

            "reason":
                gov.get(
                    "reason"
                )
        }


agent_executor = AgentExecutor()