class GovernorLayer:

    def __init__(self):
        self.last_decision = None

    def evaluate(self, intent, context=None):

        decision = {
            "allowed": True,
            "reason": None,
            "intent": intent
        }

        self.last_decision = decision
        return decision

    def report(self):

        return {
            "last_decision": self.last_decision,
            "status": "active"
        }


# SINGLETON LIMPO
governor = GovernorLayer()