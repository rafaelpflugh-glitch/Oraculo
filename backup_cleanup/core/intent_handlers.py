from memory.agent.memory_query import (
    list_projects,
    list_preferences,
    get_memory_summary,
    get_memory_status,
    get_project_summary
)

from memory.agent.agent_query import (
    get_agent_status,
    get_agent_fact
)


# =========================
# INTENT → HANDLER MAP
# =========================
def memory_projects_handler(user_message, context=None):
    return "\n".join(list_projects())


def memory_preferences_handler(user_message, context=None):
    return str(list_preferences())


def memory_summary_handler(user_message, context=None):
    return get_memory_summary()


def memory_status_handler(user_message, context=None):
    return get_memory_status()


def agent_identity_handler(user_message, context=None):
    return get_agent_status()


def system_status_handler(user_message, context=None):
    return get_agent_status()


def llm_model_handler(user_message, context=None):
    return get_agent_fact("llm_model")


def executor_handler(user_message, context=None):
    return get_agent_fact("executor")


def architecture_handler(user_message, context=None):
    return get_agent_fact("architecture")


# =========================
# REGISTRY FINAL
# =========================
INTENT_HANDLERS = {

    "memory_query_projects": memory_projects_handler,
    "memory_query_preferences": memory_preferences_handler,
    "memory_summary": memory_summary_handler,
    "memory_status": memory_status_handler,

    "agent_identity": agent_identity_handler,
    "system_status": system_status_handler,

    "agent_fact_llm_model": llm_model_handler,
    "agent_fact_executor": executor_handler,
    "agent_fact_architecture": architecture_handler,
}
