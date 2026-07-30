# memory/semantic_core.py

from memory.semantic_memory import semantic_memory


class SemanticCore:

    def __init__(self):

        self.last_fact = None

    # =====================================
    # STORE
    # =====================================
    def learn(self, fact):

        semantic_memory.store(fact)

        self.last_fact = fact

    # =====================================
    # LOAD
    # =====================================
    def knowledge(self):

        return semantic_memory.load()

    # =====================================
    # REPORT
    # =====================================
    def report(self):

        return {

            "last_fact": self.last_fact

        }


semantic_core = SemanticCore()