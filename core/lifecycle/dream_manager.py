from core.self_observer import self_observer
from core.system_evolver import evolve_system
from core.self_rewriter import self_rewriter


# =========================
# DREAM MANAGER
# =========================
class DreamManager:

    def __init__(self):

        self.last_dream = None

    # =========================
    # CONSOLIDA EXPERIÊNCIAS
    # =========================
    def consolidate_memories(self):

        observer_report = self_observer.report()

        return {

            "observer": observer_report

        }

    # =========================
    # REFLEXÃO PROFUNDA
    # =========================
    def deep_reflection(self):

        evolution = evolve_system()

        return evolution

    # =========================
    # AUTO REWRITE
    # =========================
    def rewrite_analysis(self):

        suggestions = self_rewriter.generate_rewrite_suggestions()

        return suggestions

    # =========================
    # DREAM CYCLE
    # =========================
    def dream_cycle(self):

        self.last_dream = {

            "memory":

                self.consolidate_memories(),

            "reflection":

                self.deep_reflection(),

            "rewrite":

                self.rewrite_analysis()

        }

        return self.last_dream

    # =========================
    # REPORT
    # =========================
    def report(self):

        return {

            "dream_state": "active",

            "last_dream": self.last_dream

        }


# =========================
# SINGLETON
# =========================
dream_manager = DreamManager()