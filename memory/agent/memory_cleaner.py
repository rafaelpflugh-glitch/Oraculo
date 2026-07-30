from memory.agent.memory_store import load_memory, save_memory


# =========================
# LIMPEZA DE RUÍDO
# =========================
def clean_memory():

    memory = load_memory()

    short = memory.get("short_term", [])

    cleaned = []

    for msg in short:

        # mantém só memória com peso mínimo
        if msg.get("weight", 1.0) > 0.2:

            cleaned.append(msg)

    memory["short_term"] = cleaned

    save_memory(memory)

    return len(cleaned)
