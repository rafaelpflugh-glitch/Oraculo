# core/context_engine.py

from memory.agent.short_term import get_short_term
from memory.agent.long_term import get_long_term


# =========================
# CONTEXT ENGINE (MAGUS)
# =========================
class ContextEngine:

    def __init__(self):

        self.last_context = ""

    # =========================
    # BUILD CONTEXT
    # =========================
    def build(self, input_data=None):

        context = []

        # =========================
        # SHORT TERM MEMORY
        # =========================
        short = get_short_term()

        for item in short[-5:]:

            user = item.get("user", "")
            assistant = item.get("assistant", "")

            context.append(f"Usuário: {user}")
            context.append(f"Oráculo: {assistant}")

        # =========================
        # LONG TERM MEMORY
        # =========================
        long_term = get_long_term()

        for category, entries in long_term.items():

            if not entries:
                continue

            context.append(f"\n[{category.upper()}]")

            for entry in entries[-2:]:

                if isinstance(entry, str):

                    context.append(entry[:300])

                elif isinstance(entry, dict):

                    context.append(
                        f"Usuário: {entry.get('user','')[:150]}"
                    )

                    context.append(
                        f"Oráculo: {entry.get('assistant','')[:150]}"
                    )

        result = "\n".join(context)

        self.last_context = result[:3000]

        return self.last_context

    # =========================
    # REPORT
    # =========================
    def report(self):

        return {
            "context_size": len(self.last_context),
            "preview": self.last_context[:200]
        }


# =========================
# SINGLETON (IMPORT FIX)
# =========================
context_engine = ContextEngine()