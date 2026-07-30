from core.task_engine import (
    get_pending_tasks
)


# =========================
# PLANNER ENGINE
# =========================
def build_plan():

    tasks = get_pending_tasks()

    if not tasks:

        return {

            "status": "idle",

            "current_task": None,

            "plan": []

        }

    current_task = tasks[0]

    return {

        "status": "active",

        "current_task": current_task,

        "plan": tasks

    }


# =========================
# NEXT ACTION
# =========================
def next_action():

    plan = build_plan()

    return plan["current_task"]
