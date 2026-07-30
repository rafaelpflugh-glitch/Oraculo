from memory.agent.short_term import get_short_term
from memory.agent.long_term import get_long_term


# =========================
# 🧠 ORÁCULO CONTEXT ENGINE V1
# UNIFIED MEMORY BUILDER
# =========================
def build_memory_context():

    context = []

    # =========================
    # SHORT TERM MEMORY
    # =========================
    short = get_short_term()

    for item in short:

        user = item.get("user", "")
        assistant = item.get("assistant", "")

        context.append(f"Usuário: {user}")
        context.append(f"Oráculo: {assistant}")

    # =========================
    # LONG TERM MEMORY
    # =========================
    long_term = get_long_term()

    for category, entries in long_term.items():

        context.append(f"\n[{category.upper()}]")

        for entry in entries[-5:]:

            if isinstance(entry, str):

                context.append(entry)

            elif isinstance(entry, dict):

                context.append(f"Usuário: {entry.get('user', '')}")
                context.append(f"Oráculo: {entry.get('assistant', '')}")

    return "\n".join(context)
