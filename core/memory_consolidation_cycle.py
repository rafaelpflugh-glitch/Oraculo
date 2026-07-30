from memory.agent.memory_weight import apply_memory_decay
from memory.agent.memory_organizer import organize_memory_cycle


# =========================
# MEMORY CONSOLIDATION CYCLE
# =========================
class MemoryConsolidationCycle:

    def __init__(self):

        self.last_report = None

    # =========================
    # CONSOLIDATE
    # =========================
    def consolidate(self):

        organize_memory_cycle()

        apply_memory_decay()

        self.last_report = {

            "status": "ok"

        }

        return self.last_report

    # =========================
    # REPORT
    # =========================
    def report(self):

        return {

            "memory_consolidation":

                self.last_report

        }


# =========================
# SINGLETON
# =========================
memory_consolidation_cycle = MemoryConsolidationCycle()