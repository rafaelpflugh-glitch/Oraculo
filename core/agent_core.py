from core.self_improvement_loop import run_self_improvement_cycle
from core.hermes_planner import generate_plan
from core.plan_parser import parse_plan


# =========================
# ORACLE AGENT CORE
# =========================
def run_agent(goal: str, context: str = ""):

    # =========================
    # 1. PLANEJAMENTO (HERMES)
    # =========================
    plan_text = generate_plan(goal, context)

    # =========================
    # 2. PARSE DO PLANO
    # =========================
    tasks = parse_plan(plan_text)

    results = []

    # =========================
    # 3. EXECUÇÃO PASSO A PASSO
    # =========================
    for task in tasks:

        print(f"[AGENT] Executando: {task}")

        step_result = run_self_improvement_cycle(task)

        results.append({

            "task": task,
            "result": step_result

        })

    # =========================
    # 4. RESUMO FINAL
    # =========================
    return {

        "goal": goal,
        "plan": plan_text,
        "results": results

    }
