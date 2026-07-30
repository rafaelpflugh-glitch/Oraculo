
from core.system_evolver import evolve_system
from core.router_master import route_master
from core.governor_layer import governor
from core.feedback_core import feedback_core
from core.model_executor import execute_model


# =========================
# SELF IMPROVEMENT LOOP
# =========================
def run_self_improvement_cycle(user_input: str):

    # =========================
    # 1. ESCOLHA INICIAL
    # =========================
    provider = route_master(user_input)

    provider = governor.validate_provider(

        user_input,

        provider

    )

    # =========================
    # 2. EXECUÇÃO
    # =========================
    result = execute_model(

        provider,

        user_input

    )

    # =========================
    # 3. AVALIAÇÃO DE QUALIDADE
    # =========================
    success = feedback_core.estimate_quality(

        result

    )

    latency = 1.0

    # =========================
    # 4. FEEDBACK
    # =========================
    feedback_core.register_feedback(

        provider,

        success,

        latency

    )

    # =========================
    # 5. EVOLUÇÃO
    # =========================
    evolution_report = evolve_system()

    # =========================
    # 6. RESULTADO FINAL
    # =========================
    return {

        "response": result,

        "provider": provider,

        "success": success,

        "system_health": evolution_report

    }

