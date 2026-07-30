import json
from pathlib import Path


PROJECTS_FILE = Path(

    "data/projects.json"

)


# =========================
# LOAD
# =========================
def load_projects():

    if not PROJECTS_FILE.exists():

        return []

    try:

        return json.loads(

            PROJECTS_FILE.read_text(

                encoding="utf-8"

            )

        )

    except Exception:

        return []


# =========================
# SAVE
# =========================
def save_projects(projects):

    PROJECTS_FILE.write_text(

        json.dumps(

            projects,

            indent=4,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# CREATE PROJECT
# =========================
def create_project(

    name

):

    projects = load_projects()

    projects.append(

        {

            "name": name,

            "status": "active",

            "tasks": []

        }

    )

    save_projects(

        projects

    )


# =========================
# ADD TASK
# =========================
def add_task(

    project_name,

    task_name

):

    projects = load_projects()

    for project in projects:

        if project["name"] == project_name:

            project["tasks"].append(

                {

                    "task": task_name,

                    "status": "pending"

                }

            )

    save_projects(

        projects

    )


# =========================
# COMPLETE TASK
# =========================
def complete_task(

    project_name,

    task_name

):

    projects = load_projects()

    for project in projects:

        if project["name"] == project_name:

            for task in project["tasks"]:

                if task["task"] == task_name:

                    task["status"] = "done"

    save_projects(

        projects

    )


# =========================
# GET PROJECTS
# =========================
def get_projects():

    return load_projects()
