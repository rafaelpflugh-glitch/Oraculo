import json
import os


PROJECT_MEMORY_FILE = r"C:\ORACULO\memory\agent\project_memory.json"


# =========================
# LOAD
# =========================
def load_projects():

    if not os.path.exists(PROJECT_MEMORY_FILE):

        return {}

    try:

        with open(
            PROJECT_MEMORY_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            return json.load(f)

    except:

        return {}


# =========================
# SAVE
# =========================
def save_projects(data):

    with open(
        PROJECT_MEMORY_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )


# =========================
# ADD PROJECT MEMORY
# =========================
def save_project(project_name, content):

    data = load_projects()

    if project_name not in data:

        data[project_name] = []

    data[project_name].append(content)

    save_projects(data)


# =========================
# GET PROJECT
# =========================
def get_project(project_name):

    data = load_projects()

    return data.get(project_name, [])


# =========================
# GET ALL
# =========================
def get_all_projects():

    return load_projects()
