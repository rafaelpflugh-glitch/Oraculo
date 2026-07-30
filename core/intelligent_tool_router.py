# core/intelligent_tool_router.py


class IntelligentToolRouter:

    def __init__(self):

        self.tools = {

            "terminal": "hermes",

            "network": "plugin",

            "memory": "internal",

            "reflection": "internal"

        }

    # =====================================
    # ROUTE
    # =====================================
    def route(self, intent):

        intent = intent.lower()

        if "terminal" in intent:

            return "terminal"

        if "network" in intent:

            return "network"

        if "memory" in intent:

            return "memory"

        return "reflection"

    # =====================================
    # REPORT
    # =====================================
    def report(self):

        return self.tools


intelligent_tool_router = IntelligentToolRouter()