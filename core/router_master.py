from core.feedback_analyzer import analyze_system
from core.provider_stats import load_stats
from core.governor_layer import governor



# =====================================================
# ROUTER MASTER
# ORÁCULO GENESIS
# =====================================================


def route_master(user_input: str):


    text = user_input.lower()


    stats = load_stats()


    try:

        analysis = analyze_system()

    except Exception:

        analysis = {}



    # =================================================
    # ESCOLHA BASE
    # =================================================

    base_provider = "hermes"



    # Arquitetura / código / sistema
    if any(word in text for word in [

        "arquitetura",
        "sistema",
        "código",
        "codigo",
        "projeto",
        "debug"

    ]):

        base_provider = "hermes"



    # Explicações gerais

    elif any(word in text for word in [

        "explique",
        "como funciona",
        "por que",
        "o que é",
        "oque é"

    ]):

        base_provider = "qwen"



    # Curto e conversa → modelo rápido

    elif len(text) < 40:


        fastest = analysis.get(

            "fastest_provider"

        )


        if fastest:

            base_provider = fastest



    # =================================================
    # GOVERNOR
    # =================================================


    decision = governor.validate(

        user_input=user_input,

        proposed_provider=base_provider

    )



    # =================================================
    # RETORNO PADRÃO GENESIS
    # =================================================


    return {


        "provider":

            decision.get(

                "provider",

                base_provider

            ),


        "reason":

            decision.get(

                "reason",

                "default routing"

            ),


        "blocked":

            decision.get(

                "blocked",

                False

            ),


        "overrides":

            decision.get(

                "overrides",

                {}

            ),


        "original_provider":

            base_provider

    }