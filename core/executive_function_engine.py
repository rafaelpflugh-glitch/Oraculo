class ExecutiveFunctionEngine:

    def plan(
        self,
        intent,
        skill,
        tools,
        context
    ):

        plan = {
            "steps": [],
            "strategy": "default",
            "risk": "low",
            "intent": intent,
            "skill": skill,
            "tools": tools
        }

        # =====================
        # TOOL PRIORITY
        # =====================

        if tools:

            for tool in tools:

                plan["steps"].append({
                    "type": "tool",
                    "tool": tool
                })

            plan["strategy"] = "tool_priority"

            return plan

        # =====================
        # SKILL EXECUTION
        # =====================

        if skill:

            skill_name = getattr(
                skill,
                "name",
                skill
            )

            plan["steps"].append({
                "type": "skill",
                "skill": skill_name
            })

            plan["strategy"] = "skill_priority"

            return plan

        # =====================
        # FALLBACK LLM
        # =====================

        plan["steps"].append({
            "type": "llm",
            "prompt": str(
                context.get(
                    "stimulus",
                    {}
                )
            )
        })

        plan["strategy"] = "llm_fallback"

        return plan


executive_function_engine = (
    ExecutiveFunctionEngine()
)