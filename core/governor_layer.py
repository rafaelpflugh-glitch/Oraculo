# =====================================================
# ORÁCULO GENESIS
# GOVERNOR LAYER
# Camada de governança e compatibilidade
# =====================================================


class GovernorLayer:

    def __init__(self):

        self.last_decision = None



    # =====================================================
    # DECISÃO PRINCIPAL
    # =====================================================

    def evaluate(
        self,
        intent,
        context=None
    ):


        decision = {


            "allowed": True,


            "blocked": False,


            "reason": None,


            "intent": intent,


            "provider": "hermes3:latest",


            "overrides": {}

        }


        self.last_decision = decision


        return decision



    # =====================================================
    # VALIDAÇÃO DE PROVIDER
    #
    # Compatibilidade Genesis
    #
    # Controla modelos permitidos
    #
    # =====================================================

    def validate_provider(
        self,
        provider=None,
        context=None,
        **kwargs
    ):


        allowed_providers = [

            "hermes3:latest",

            "qwen2.5:7b",

            "llama3.1:latest"

        ]


        if provider is None:

            provider = "hermes3:latest"



        decision = {


            "allowed": provider in allowed_providers,


            "blocked": provider not in allowed_providers,


            "provider": provider,


            "reason": None

        }



        if decision["blocked"]:

            decision["reason"] = (

                f"Provider não autorizado: {provider}"

            )



        return decision



    # =====================================================
    # API ANTIGA
    #
    # Mantém compatibilidade
    #
    # =====================================================

    def validate(
        self,
        action=None,
        intent=None,
        context=None,
        user_input=None,
        **kwargs
    ):


        if intent is None:

            intent = action


        if intent is None:

            intent = user_input


        if intent is None:

            intent = "unknown"



        return self.evaluate(

            intent=intent,

            context=context

        )



    # =====================================================
    # STATUS
    # =====================================================

    def report(self):

        return {

            "last_decision": self.last_decision,

            "status": "active"

        }



# =====================================================
# SINGLETON GLOBAL
# =====================================================

governor = GovernorLayer()
governor_layer = governor  # Mantém compatibilidade com quem importa com _layer