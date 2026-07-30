# core/lifecycle/memory_consolidation_cycle.py

from memory.episodic_memory import load_episodes
from memory.semantic_memory import (
    load_semantic_memory,
    save_semantic_memory
)


# =========================
# MEMORY CONSOLIDATION
# =========================
class MemoryConsolidationCycle:

    def __init__(self):

        self.last_consolidation = {}

    # =========================
    # CONSOLIDAR
    # =========================
    def consolidate(self):

        episodes = load_episodes()

        semantic = load_semantic_memory()

        # junta todos os episódios em texto
        text = " ".join(

            str(ep.get("text", ""))

            for ep in episodes

        ).lower()

        # =========================
        # DETECTA EDITOR
        # =========================
        if "vscode" in text:

            semantic["editor"] = "vscode"

        # =========================
        # ESTILO DE CÓDIGO
        # =========================
        if "código completo" in text:

            semantic["coding_style"] = "codigo_completo"

        # =========================
        # MÉTODO DE TRABALHO
        # =========================
        if "passos pequenos" in text:

            semantic["project_method"] = "passos_pequenos"

        # =========================
        # INTERESSES
        # =========================
        interests = semantic.get(
            "interests",
            []
        )

        if "arquitetura" in text:

            if "arquitetura" not in interests:

                interests.append(
                    "arquitetura"
                )

        semantic["interests"] = interests

        save_semantic_memory(
            semantic
        )

        self.last_consolidation = semantic

        return semantic

    # =========================
    # REPORT
    # =========================
    def report(self):

        return {

            "semantic_memory":

                self.last_consolidation

        }


# =========================
# SINGLETON
# =========================
memory_consolidation_cycle = (

    MemoryConsolidationCycle()

)