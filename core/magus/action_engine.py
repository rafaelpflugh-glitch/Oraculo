# ==========================================
# MAGUS ACTION ENGINE
# MAGUS V0.2
#
# IMPORTANTE:
# Nesta versão o Magus NÃO executa ferramentas.
# Ele apenas propõe uma ação.
# ==========================================


class ActionEngine:

    def process(
        self,
        decision,
        reflection
    ):

        intent = decision.get(
            "intent",
            "observe"
        )

        urgency = decision.get(
            "urgency",
            "low"
        )

        action = self._build_action(
            intent
        )

        return {

            "status": "proposed",

            "intent": intent,

            "urgency": urgency,

            "action": action,

            "requires_authorization": True,

            "executed": False

        }

    def _build_action(
        self,
        intent
    ):

        actions = {

            "answer":
                "produzir uma resposta ao estímulo",

            "investigate":
                "investigar o problema identificado",

            "learn":
                "registrar e analisar oportunidade de aprendizado",

            "assist_project":
                "recuperar contexto e auxiliar no projeto",

            "prioritize":
                "elevar a prioridade do estímulo",

            "consider":
                "manter o estímulo em observação ativa",

            "observe":
                "observar o estímulo sem executar ação"

        }

        return actions.get(
            intent,
            "observar o estímulo"
        )


action_engine = ActionEngine()