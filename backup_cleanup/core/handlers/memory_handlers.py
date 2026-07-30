from memory.agent.memory_query import (
    list_projects,
    list_preferences,
    get_memory_summary,
    get_memory_status
)

from memory.agent.memory_query import get_project_summary


# =========================
# MEMORY HANDLERS
# =========================

def memory_query_projects(user_message, context=None):
    return "\n".join(list_projects())


def memory_query_preferences(user_message, context=None):
    return str(list_preferences())


def memory_summary(user_message, context=None):
    return get_memory_summary()


def memory_status(user_message, context=None):
    return get_memory_status()


def semantic_project_handler(user_message, context=None):

    if not context:
        return None

    project = context.get("project")

    if not project:
        return None

    summary = context.get("summary")

    if summary:
        return summary

    return f"Projeto encontrado: {project}"


MEMORY_HANDLERS = {
    "memory_query_projects": memory_query_projects,
    "memory_query_preferences": memory_query_preferences,
    "memory_summary": memory_summary,
    "memory_status": memory_status,
}
