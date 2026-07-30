from memory.agent.project_memory import (
    get_project,
    get_all_projects
)

from memory.agent.preference_memory import (
    get_all_preferences
)


# =========================
# PROJECTS
# =========================
def list_projects():

    data = get_all_projects()

    return list(data.keys())


# =========================
# PROJECT DETAILS
# =========================
def get_project_summary(project_name):

    entries = get_project(project_name)

    if not entries:

        return f"Nenhuma memória encontrada para {project_name}"

    text = f"\nPROJETO: {project_name}\n\n"

    for item in entries[-10:]:

        text += f"""
Usuário: {item['user']}
Oráculo: {item['assistant']}

"""

    return text


# =========================
# PROJECT EXISTS
# =========================
def project_exists(project_name):

    data = get_all_projects()

    return project_name in data


# =========================
# GET PROJECT COUNT
# =========================
def get_project_count(project_name):

    entries = get_project(project_name)

    return len(entries)


# =========================
# PREFERENCES
# =========================
def list_preferences():

    return get_all_preferences()


# =========================
# MEMORY SUMMARY
# =========================
def get_memory_summary():

    projects = list_projects()

    prefs = list_preferences()

    return f"""
Projetos conhecidos:

{projects}

Quantidade de projetos:

{len(projects)}

Preferências armazenadas:

{len(prefs)}
"""


# =========================
# FULL STATUS
# =========================
def get_memory_status():

    projects = get_all_projects()

    prefs = get_all_preferences()

    text = "\n=== MEMÓRIA ORÁCULO ===\n\n"

    text += "Projetos:\n"

    for project in projects:

        text += f"- {project} ({len(projects[project])} registros)\n"

    text += "\n"

    text += f"Preferências: {len(prefs)}\n"

    return text
