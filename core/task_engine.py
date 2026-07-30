import json
from pathlib import Path


TASKS_FILE = Path(

    "data/tasks.json"

)


# =========================
# LOAD
# =========================
def load_tasks():

    if not TASKS_FILE.exists():

        return []

    try:

        return json.loads(

            TASKS_FILE.read_text(

                encoding="utf-8"

            )

        )

    except Exception:

        return []


# =========================
# SAVE
# =========================
def save_tasks(tasks):

    TASKS_FILE.write_text(

        json.dumps(

            tasks,

            indent=4,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# ADD TASK
# =========================
def add_task(

    name,

    priority=5,

    parent=None

):

    tasks = load_tasks()

    tasks.append(

        {

            "name": name,

            "priority": priority,

            "status": "pending",

            "parent": parent

        }

    )

    save_tasks(

        tasks

    )


# =========================
# COMPLETE
# =========================
def complete_task(name):

    tasks = load_tasks()

    for task in tasks:

        if task["name"] == name:

            task["status"] = "done"

    save_tasks(tasks)


# =========================
# GET PENDING
# =========================
def get_pending_tasks():

    tasks = load_tasks()

    pending = [

        task

        for task in tasks

        if task["status"] == "pending"

    ]

    pending.sort(

        key=lambda x:

        x["priority"],

        reverse=True

    )

    return pending


# =========================
# NEXT TASK
# =========================
def next_task():

    pending = get_pending_tasks()

    if pending:

        return pending[0]

    return None
