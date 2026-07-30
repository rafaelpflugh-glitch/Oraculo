# core/lifecycle/semantic_cycle.py

from memory.semantic_memory import load_semantic_memory


# =================================
# SEMANTIC CYCLE
# =================================
class SemanticCycle:

    def __init__(self):

        self.last_report = {

            "count": 0,

            "knowledge": {}

        }

    # =================================
    # UPDATE
    # =================================
    def update(self):

        try:

            memory = load_semantic_memory()

            self.last_report = {

                "count": len(memory),

                "knowledge": memory

            }

        except Exception as e:

            self.last_report = {

                "count": 0,

                "knowledge": {},

                "error": str(e)

            }

    # =================================
    # REPORT
    # =================================
    def report(self):

        return self.last_report

    # =================================
    # RESET
    # =================================
    def reset(self):

        self.last_report = {

            "count": 0,

            "knowledge": {}

        }


# =================================
# SINGLETON
# =================================
semantic_cycle = SemanticCycle()