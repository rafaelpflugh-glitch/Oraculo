class GovernanceEngine:

    def validate(self, action=None, intent=None):
        return True

    def evaluate(self, action=None, intent=None, context=None):

        return {
            "allowed": True,
            "reason": None,
            "suggestion": None
        }


governance_engine = GovernanceEngine()

# 🚨 IMPORTANTE: NÃO CRIAR ALIAS "governor" AQUI