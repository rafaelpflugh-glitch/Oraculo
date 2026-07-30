# core/agent_executor.py

import time
from typing import Any, Dict, Optional

from core.skill_engine import skill_engine
from core.governor_layer import governor
from core.intent_engine import classify_intent

from core.context_engine import context_engine
from memory.memory_engine import memory_engine

from core.tool_ecosystem import tool_ecosystem
from core.llm import llm

from core.self_model_engine import self_model_engine
from core.executive_function_engine import executive_function_engine


# ==================================
# AGENT EXECUTOR
# ==================================
class AgentExecutor:

    def __init__(self):

        self.last_action = None

        self.last_intent = None

        self.execution_log = []

    # ==================================
    # MAIN ENTRY POINT
    # ==================================
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:

        start_time = time.time()

        # ==================================
        # 1. CONTEXT BUILDING
        # ==================================
        context = context_engine.build(input_data)

        # ==================================
        # 2. INTENT PARSING
        # ==================================
        intent = classify_intent(
            input_data=input_data,
            context=context
        )

        self.last_intent = intent

        # ==================================
        # 3. GOVERNOR CHECK (SAFETY / LIMITS)
        # ==================================
        gov_decision = governor.evaluate(
            intent=intent,
            context=context
        )

        if not gov_decision["allowed"]:

            return self._deny(gov_decision)

        # ==================================
        # 4. SKILL SELECTION (CORE MAGIC)
        # ==================================
        selected_skill = skill_engine.select_skill(
            intent=intent,
            context=context
        )

        # ==================================
        # 5. TOOL SELECTION (IF NEEDED)
        # ==================================
        tools = tool_ecosystem.resolve_tools(
            intent=intent,
            skill=selected_skill,
            context=context
        )

        # ==================================
        # 6. EXECUTION PLANNING
        # ==================================
        plan = executive_function_engine.plan(
            intent=intent,
            skill=selected_skill,
            tools=tools,
            context=context
        )

        # ==================================
        # 7. EXECUTION (ACTION PHASE)
        # ==================================
        result = self._run_execution(
            plan=plan,
            context=context
        )

        # ==================================
        # 8. MEMORY WRITEBACK
        # ==================================
        memory_engine.store_interaction(
            input_data=input_data,
            intent=intent,
            result=result
        )

        # ==================================
        # 9. SELF MODEL UPDATE
        # ==================================
        self_model_engine.update(
            interaction={
                "intent": intent,
                "result": result,
                "skill": selected_skill
            }
        )

        # ==================================
        # 10. LOG
        # ==================================
        execution_time = time.time() - start_time

        log_entry = {

            "intent": intent,

            "skill": selected_skill.name if selected_skill else None,

            "tools": tools,

            "execution_time": execution_time,

            "timestamp": time.time()

        }

        self.execution_log.append(log_entry)

        self.last_action = result

        return {

            "result": result,

            "intent": intent,

            "skill_used": selected_skill.name if selected_skill else None,

            "tools_used": tools,

            "execution_time": execution_time

        }

    # ==================================
    # EXECUTION CORE
    # ==================================
    def _run_execution(
        self,
        plan: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Any:

        try:

            # Skill execution
            if plan.get("type") == "skill":

                return skill_engine.run(
                    skill_name=plan["skill"],
                    input_data=context
                )

            # Tool execution
            if plan.get("type") == "tool":

                return tool_ecosystem.execute(
                    tool_name=plan["tool"],
                    args=plan.get("args", {})
                )

            # LLM fallback execution
            if plan.get("type") == "llm":

                return llm.generate(
                    prompt=plan["prompt"],
                    context=context
                )

            return {
                "status": "no_execution_path",
                "plan": plan
            }

        except Exception as e:

            return {
                "error": str(e),
                "plan": plan
            }

    # ==================================
    # DENIAL FLOW
    # ==================================
    def _deny(self, gov_decision: Dict[str, Any]) -> Dict[str, Any]:

        return {

            "status": "blocked_by_governor",

            "reason": gov_decision.get("reason", "unknown"),

            "suggestion": gov_decision.get("suggestion")

        }


# ==================================
# SINGLETON
# ==================================
agent_executor = AgentExecutor()
