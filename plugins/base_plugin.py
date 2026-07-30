class BasePlugin:

    name = "base"
    intents = []

    def can_handle(self, intent: str) -> bool:
        return intent in self.intents

    def execute(self, user_message: str, context=None):
        raise NotImplementedError 
