from plugins.base_plugin import BasePlugin
from skills.terminal_skill import run


class TerminalPlugin(BasePlugin):

    name = "terminal"
    intents = ["terminal"]

    def execute(self, user_message: str, context=None):

        return run(user_message)


plugin = TerminalPlugin()
