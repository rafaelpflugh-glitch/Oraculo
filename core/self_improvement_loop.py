from core.system_evolver import evolve_system
from core.router_master import route_master
from core.governor_layer import governor
from core.feedback_core import feedback_core
from core.model_executor import execute_model



# =====================================================
# SELF IMPROVEMENT LOOP
# ORÁCULO GENESIS
# =====================================================


def run_self_improvement_cycle(user_input: str):


    # =================================================
    # 1. ESCOLHA INICIAL DO ROUTER
    # =================================================

    route = route_master(

        user_input

    )


    # Router pode retornar string ou dict
    # compatibilidade Genesis

    if isinstance(route, dict):

        provider = route.get(

            "provider",

            "hermes"

        )

    else:

        provider = route



    # =================================================
    # 2. GOVERNANÇA DO PROVIDER
    # =================================================

    validation = governor.validate(

        user_input=user_input,

        proposed_provider=provider

    )


    if isinstance(validation, dict):


        if validation.get(

            "blocked",

            False

        ):

            provider = "hermes"


        else:

            provider = validation.get(

                "provider",

                provider

            )



    # =================================================
    # 3. EXECUÇÃO DO MODELO
    # =================================================

    result = execute_model(

        provider,

        user_input

    )



    # =================================================
    # 4. AVALIAÇÃO DE QUALIDADE
    # =================================================

    success = feedback_core.estimate_quality(

        result

    )


    latency = 1.0



    # =================================================
    # 5. FEEDBACK
    # =================================================

    feedback_core.register_feedback(

        provider,

        success,

        latency

    )



    # =================================================
    # 6. EVOLUÇÃO DO SISTEMA
    # =================================================

    evolution_report = evolve_system()



    # =================================================
    # 7. RETORNO
    # =================================================

    return {


        "response": result,


        "provider": provider,


        "success": success,


        "system_health": evolution_report

    }