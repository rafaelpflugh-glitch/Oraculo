
from core.hermes_planner import generate_plan
from core.plan_parser import parse_plan
from core.self_improvement_loop import run_self_improvement_cycle
from core.system_evolver import evolve_system
from core.router_master import route_master
from core.governor_layer import governor
from core.feedback_core import feedback_core


# =========================
# MULTI-AGENT CORE
# =========================
def run_multi_agent(

        goal: str,

        context: str = ""

):

    # =========================
    # 1. AGENTE PLANEJADOR
    # =========================
    plan_text = generate_plan(

        goal,

        context

    )

    tasks = parse_plan(

        plan_text

    )

    results = []

    # =========================
    # 2. EXECUTOR
    # =========================
    for task in tasks:

        provider = route_master(

            task

        )

        provider = governor.validate_provider(

            task,

            provider

        )

        result = run_self_improvement_cycle(

            task

        )

        success = feedback_core.estimate_quality(

            result["response"]

        )

        feedback_core.register_feedback(

            provider,

            success,

            latency=1.0

        )

        results.append({

            "task": task,

            "provider": provider,

            "result": result["response"],

            "success": success

        })

    # =========================
    # 3. AGENTE CRÍTICO
    # =========================
    evolution = evolve_system()

    # =========================
    # 4. RESUMO FINAL
    # =========================
    return {

        "goal": goal,

        "plan": plan_text,

        "results": results,

        "system_evolution": evolution

    }

