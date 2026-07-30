import json
from pathlib import Path


# =========================
# DATABASE FILE
# =========================
GOAL_FILE = Path(

    "data/goals/goals.json"

)


# =========================
# LOAD
# =========================
def load_goals():

    if not GOAL_FILE.exists():

        GOAL_FILE.parent.mkdir(

            parents=True,

            exist_ok=True

        )

        GOAL_FILE.write_text(

            "[]",

            encoding="utf-8"

        )

    try:

        return json.loads(

            GOAL_FILE.read_text(

                encoding="utf-8"

            )

        )

    except Exception:

        return []


# =========================
# SAVE
# =========================
def save_goals(goals):

    GOAL_FILE.write_text(

        json.dumps(

            goals,

            indent=2,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# ADD GOAL
# =========================
def add_goal(

        title,

        description):

    goals = load_goals()

    # evita duplicatas
    for goal in goals:

        if goal["title"].lower() == title.lower():

            return False

    goals.append(

        {

            "title": title,

            "description": description,

            "status": "active",

            "subtasks": []

        }

    )

    save_goals(

        goals

    )

    return True


# =========================
# LIST ALL GOALS
# =========================
def list_goals():

    return load_goals()


# =========================
# GET ACTIVE GOALS
# =========================
def get_active_goals():

    return [

        goal

        for goal in load_goals()

        if goal["status"] == "active"

    ]


# =========================
# FIND GOAL
# =========================
def find_goal(title):

    goals = load_goals()

    for goal in goals:

        if goal["title"].lower() == title.lower():

            return goal

    return None


# =========================
# ADD SUBTASK
# =========================
def add_subtask(

        goal_title,

        task):

    goals = load_goals()

    for goal in goals:

        if goal["title"].lower() == goal_title.lower():

            # evita repetição

            for subtask in goal["subtasks"]:

                if subtask["task"].lower() == task.lower():

                    save_goals(

                        goals

                    )

                    return False

            goal["subtasks"].append(

                {

                    "task": task,

                    "done": False

                }

            )

            save_goals(

                goals

            )

            return True

    return False


# =========================
# COMPLETE SUBTASK
# =========================
def complete_subtask(

        goal_title,

        index):

    goals = load_goals()

    for goal in goals:

        if goal["title"].lower() == goal_title.lower():

            if index < len(goal["subtasks"]):

                goal["subtasks"][index]["done"] = True

                save_goals(

                    goals

                )

                return True

    return False


# =========================
# COMPLETE GOAL
# =========================
def complete_goal(title):

    goals = load_goals()

    for goal in goals:

        if goal["title"].lower() == title.lower():

            goal["status"] = "completed"

            save_goals(

                goals

            )

            return True

    return False


# =========================
# DELETE GOAL
# =========================
def delete_goal(title):

    goals = load_goals()

    goals = [

        goal

        for goal in goals

        if goal["title"].lower() != title.lower()

    ]

    save_goals(

        goals

    )


# =========================
# DELETE COMPLETED GOALS
# =========================
def delete_completed_goals():

    goals = load_goals()

    goals = [

        goal

        for goal in goals

        if goal["status"] != "completed"

    ]

    save_goals(

        goals

    )


# =========================
# GOAL PROGRESS
# =========================
def get_goal_progress(title):

    goal = find_goal(

        title

    )

    if goal is None:

        return None

    total = len(

        goal["subtasks"]

    )

    if total == 0:

        return 0

    completed = sum(

        1

        for task in goal["subtasks"]

        if task["done"]

    )

    return round(

        (

            completed /

            total

        ) * 100,

        2

    )
