from core.goal_manager import (
    find_goal,
    complete_subtask,
    complete_goal
)

from core.skill_runner import run_skill


# =========================
# EXECUTOR DE GOALS
# =========================
def execute_goal(goal_title):

    goal = find_goal(goal_title)

    if not goal:

        return False

    subtasks = goal.get("subtasks", [])

    results = []

    for i, task in enumerate(subtasks):

        if task.get("done"):

            continue

        result = run_skill(

            "terminal_skill",

            task["task"]

        )

        complete_subtask(

            goal_title,

            i

        )

        results.append(

            {

                "task": task["task"],

                "result": result

            }

        )

    # se todas concluídas
    all_done = all(

        t.get("done")

        for t in goal["subtasks"]

    )

    if all_done:

        complete_goal(goal_title)

    return results
