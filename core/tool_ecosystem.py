import os


class ToolEcosystem:

    def __init__(self):
        self.last_result = None

    # =====================
    # FILESYSTEM
    # =====================

    def filesystem(self, path="."):

        try:

            files = os.listdir(path)

            result = {
                "status": "success",
                "path": os.path.abspath(path),
                "files": files
            }

        except Exception as e:

            result = {
                "status": "error",
                "error": str(e)
            }

        self.last_result = result

        return result

    # =====================
    # SYSTEM STATUS
    # =====================

    def system_status(self):

        result = {
            "status": "online",
            "brain": "MAGUS",
            "memory": "active"
        }

        self.last_result = result

        return result

    # =====================
    # RESOLVE TOOLS
    # =====================

    def resolve_tools(
        self,
        intent=None,
        skill=None,
        context=None,
        **kwargs
    ):

        tools = []

        intent_name = None

        if isinstance(intent, dict):
            intent_name = intent.get("intent")

        if intent_name in [
            "filesystem",
            "list_files",
            "memory_query_projects"
        ]:
            tools.append("filesystem")

        if intent_name in [
            "system_status",
            "status"
        ]:
            tools.append("system_status")

        return tools

    # =====================
    # EXECUTE
    # =====================

    def execute(
        self,
        tool_name,
        args=None
    ):

        args = args or {}

        if tool_name == "filesystem":
            return self.filesystem(**args)

        if tool_name == "system_status":
            return self.system_status()

        return {
            "status": "unknown_tool",
            "tool": tool_name
        }

    # =====================
    # REPORT
    # =====================

    def report(self):
        return self.last_result

    # =====================
    # RESET
    # =====================

    def reset(self):

        self.last_result = None

        return {
            "status": "reset"
        }


# =====================================================
# INSTÂNCIA GLOBAL
# =====================================================

tool_ecosystem = ToolEcosystem()


# =====================================================
# API DE COMPATIBILIDADE (GENESIS)
# =====================================================

def execute_tool(tool_name, args=None):
    return tool_ecosystem.execute(tool_name, args)


def resolve_tools(intent=None, skill=None, context=None, **kwargs):
    return tool_ecosystem.resolve_tools(
        intent=intent,
        skill=skill,
        context=context,
        **kwargs
    )


def system_status():
    return tool_ecosystem.system_status()


def filesystem(path="."):
    return tool_ecosystem.filesystem(path)