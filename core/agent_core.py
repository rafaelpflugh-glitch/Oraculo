from core.self_improvement_loop import run_self_improvement_cycle
from core.hermes_planner import generate_plan
from core.plan_parser import parse_plan
from core.conversation_engine import conversation_engine


# =====================================================
# ORACLE AGENT CORE
# =====================================================

def run_agent(goal: str, context: str = ""):

    # =================================================
    # DECISÃO DO CÉREBRO
    # =================================================

    decision = conversation_engine.classify(goal)

    # =================================================
    # MODO CONVERSA
    # =================================================

    if decision.mode == "conversation":

        result = run_self_improvement_cycle(goal)

        return {
            "goal": goal,
            "mode": "conversation",
            "decision": {
                "confidence": decision.confidence,
                "reason": decision.reason
            },
            "results": [
                {
                    "task": goal,
                    "result": result
                }
            ]
        }

    # =================================================
    # MODO AGENTE
    # =================================================

    plan_text = generate_plan(goal, context)

    tasks = parse_plan(plan_text)

    # fallback caso Hermes retorne vazio
    if not tasks:
        tasks = [goal]

    results = []

    for task in tasks:

        print(f"[AGENT] Executando: {task}")

        step_result = run_self_improvement_cycle(task)

        results.append(
            {
                "task": task,
                "result": step_result
            }
        )

    return {
        "goal": goal,
        "mode": "agent",
        "decision": {
            "confidence": decision.confidence,
            "reason": decision.reason
        },
        "plan": plan_text,
        "results": results
    }