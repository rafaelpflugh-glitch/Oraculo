# core/tool_router.py

from typing import Dict, Any, List, Optional

from core.hermes_bridge import hermes_bridge
from core.governor_layer import governor


# ==================================
# TOOL ROUTER (MAGUS LAYER)
# ==================================
class ToolRouter:

    def __init__(self):

        self.tool_registry = {}

        self.execution_history = []

    # ==================================
    # REGISTER TOOL
    # ==================================
    def register_tool(
        self,
        name: str,
        tool: Any,
        priority: float = 0.5
    ):

        self.tool_registry[name] = {

            "tool": tool,

            "priority": priority,

            "usage_count": 0,

            "success_rate": 1.0

        }

    # ==================================
    # SELECT TOOL
    # ==================================
    def select_tool(
        self,
        intent: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Optional[str]:

        scored_tools = []

        for name, meta in self.tool_registry.items():

            score = self._calculate_score(
                meta,
                intent,
                context
            )

            scored_tools.append((name, score))

        if not scored_tools:

            return None

        scored_tools.sort(
            key=lambda x: x[1],
            reverse=True
        )

        return scored_tools[0][0]

    # ==================================
    # SCORE SYSTEM
    # ==================================
    def _calculate_score(
        self,
        tool_meta: Dict[str, Any],
        intent: Dict[str, Any],
        context: Dict[str, Any]
    ) -> float:

        base = tool_meta["priority"]

        success_bonus = tool_meta["success_rate"] * 0.4

        usage_penalty = max(
            0.0,
            1.0 - (tool_meta["usage_count"] * 0.01)
        )

        intent_match = 0.0

        if intent.get("tool_hint") in self.tool_registry:

            intent_match = 0.6

        return base + success_bonus + usage_penalty + intent_match

    # ==================================
    # EXECUTE TOOL VIA HERMES
    # ==================================
    def execute_tool(
        self,
        tool_name: str,
        args: Dict[str, Any]
    ) -> Any:

        tool_meta = self.tool_registry.get(tool_name)

        if not tool_meta:

            return {
                "error": "tool_not_found"
            }

        tool_meta["usage_count"] += 1

        try:

            result = hermes_bridge.execute(
                tool_name,
                args
            )

            self.execution_history.append({

                "tool": tool_name,

                "success": True,

                "args": args

            })

            return result

        except Exception as e:

            tool_meta["success_rate"] *= 0.95

            self.execution_history.append({

                "tool": tool_name,

                "success": False,

                "error": str(e)

            })

            return {
                "error": str(e)
            }


# ==================================
# SINGLETON
# ==================================
tool_router = ToolRouter()