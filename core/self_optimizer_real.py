from core.self_observer import self_observer

from core.goal_manager import (
    add_goal,
    get_active_goals
)


# =========================
# SELF OPTIMIZER REAL
# =========================
def optimize_system():

    report = self_observer.report()

    recommendations = report.get(
        "recommendations",
        []
    )

    suggestions = []

    # metas já existentes
    active_titles = [

        goal["title"].lower()

        for goal in get_active_goals()

    ]

    # cria metas automaticamente
    for item in recommendations:

        area = item["area"]

        title = f"Melhorar {area}"

        if title.lower() not in active_titles:

            add_goal(

                title,

                item["suggestion"]

            )

            suggestions.append(

                f"Nova meta criada: {title}"

            )

    return {

        "suggestions": suggestions

    }
