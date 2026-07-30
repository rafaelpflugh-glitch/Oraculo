# core/hermes_bridge.py

from integrations.hermes_adapter import hermes_adapter


# ==================================
# HERMES BRIDGE
# ==================================
class HermesBridge:

    def __init__(self):

        self.adapter = hermes_adapter

    def execute(
        self,
        tool_name: str,
        args: dict
    ):

        if tool_name == "terminal":

            return self.adapter.safe_execute(

                args.get("command", "")

            )

        if tool_name == "system":

            return self.adapter.safe_execute(

                args.get("command", "")

            )

        return {

            "error": "unknown_tool",

            "tool": tool_name

        }


# ==================================
# SINGLETON
# ==================================
hermes_bridge = HermesBridge()