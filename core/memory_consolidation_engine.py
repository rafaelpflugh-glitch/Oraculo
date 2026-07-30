# core/memory_consolidation_engine.py

from datetime import datetime

from memory.conversation_memory import (
    load_conversation_memory
)

from memory.semantic_memory import (
    semantic_memory
)

from memory.episodic_memory import (
    episodic_memory
)


# ==================================
# MEMORY CONSOLIDATION ENGINE
# ==================================
class MemoryConsolidationEngine:

    def __init__(self):

        self.last_consolidation = {}

    # ==================================
    # CONSOLIDAR MEMÓRIAS
    # ==================================
    def consolidate(self):

        try:

            conversations = (
                load_conversation_memory()
            )

        except Exception:

            conversations = []

        semantic_added = 0
        episodic_added = 0

        # ==================================
        # PERCORRE CONVERSAS
        # ==================================
        for item in conversations[-20:]:

            question = item.get(
                "question",
                ""
            )

            answer = item.get(
                "answer",
                ""
            )

            text = (
                f"Q: {question}\n"
                f"A: {answer}"
            )

            # --------------------------
            # SEMÂNTICA
            # --------------------------
            try:

                semantic_memory.add_memory(
                    text=text,
                    source="conversation"
                )

                semantic_added += 1

            except Exception:

                pass

            # --------------------------
            # EPISÓDICA
            # --------------------------
            try:

                episode = {

                    "timestamp":
                        datetime.now().isoformat(),

                    "event":
                        question,

                    "response":
                        answer

                }

                episodic_memory.save_episode(
                    episode
                )

                episodic_added += 1

            except Exception:

                pass

        # ==================================
        # RELATÓRIO
        # ==================================
        self.last_consolidation = {

            "timestamp":

                datetime.now().isoformat(),

            "semantic_added":

                semantic_added,

            "episodic_added":

                episodic_added

        }

        return self.last_consolidation

    # ==================================
    # REPORT
    # ==================================
    def report(self):

        return self.last_consolidation


# ==================================
# SINGLETON
# ==================================
memory_consolidation_engine = (
    MemoryConsolidationEngine()
)