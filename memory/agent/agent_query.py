from memory.agent.agent_memory import (
    get_fact,
    get_all_facts
)


# =========================
# AGENT STATUS
# =========================
def get_agent_status():

    data = get_all_facts()

    text = "\n=== ORÁCULO ===\n\n"

    for key, value in data.items():

        text += f"{key}: {value}\n"

    return text


# =========================
# AGENT FACT
# =========================
def get_agent_fact(key):

    value = get_fact(key)

    if value is None:

        return "Informação não encontrada."

    return str(value)
