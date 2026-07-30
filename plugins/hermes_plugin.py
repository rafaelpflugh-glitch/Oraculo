from plugins.base_plugin import BasePlugin
from integrations.hermes_adapter import run_hermes_skill


class HermesPlugin(BasePlugin):

    name = "hermes"
    intents = ["hermes"]

    def execute(self, user_message: str, context=None):

        return run_hermes_skill(
            skill_name="auto",
            payload={"input": user_message}
        )


plugin = HermesPlugin() 
