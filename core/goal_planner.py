from core.goal_manager import (
    find_goal,
    add_subtask
)

from core.hermes_planner import (
    generate_plan
)

from core.plan_parser import (
    parse_plan
)


# =========================
# PLAN GOAL
# =========================
def plan_goal(goal_title):

    goal = find_goal(

        goal_title

    )

    if goal is None:

        return False

    # descrição da meta
    description = goal.get(

        "description",

        ""

    )

    # Hermes
    plan_text = generate_plan(

        goal_title,

        description

    )

    # Parser
    tasks = parse_plan(

        plan_text

    )

    # Goal Manager
    for task in tasks:

        add_subtask(

            goal_title,

            task

        )

    return tasks
