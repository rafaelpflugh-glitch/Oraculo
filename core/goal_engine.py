import json
from pathlib import Path


GOALS_FILE = Path(

    "data/goals.json"

)


# =========================
# LOAD
# =========================
def load_goals():

    if not GOALS_FILE.exists():

        return []

    try:

        return json.loads(

            GOALS_FILE.read_text(

                encoding="utf-8"

            )

        )

    except Exception:

        return []


# =========================
# SAVE
# =========================
def save_goals(goals):

    GOALS_FILE.write_text(

        json.dumps(

            goals,

            indent=4,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# ADD GOAL
# =========================
def add_goal(

    goal,

    priority=5

):

    goals = load_goals()

    goals.append(

        {

            "goal": goal,

            "priority": priority,

            "status": "pending"

        }

    )

    save_goals(

        goals

    )


# =========================
# GET ACTIVE GOALS
# =========================
def get_goals():

    goals = load_goals()

    goals.sort(

        key=lambda x:

        x["priority"],

        reverse=True

    )

    return goals


# =========================
# COMPLETE GOAL
# =========================
def complete_goal(goal_name):

    goals = load_goals()

    for goal in goals:

        if goal["goal"] == goal_name:

            goal["status"] = "done"

    save_goals(

        goals

    )
