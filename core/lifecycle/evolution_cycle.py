# core/lifecycle/evolution_cycle.py

from datetime import datetime

from core.system_evolver import evolve_system
from core.self_observer import self_observer
from core.self_rewriter import self_rewriter


# =================================
# EVOLUTION CYCLE
# =================================
class EvolutionCycle:

    def __init__(self):

        self.last_report = None

    # =================================
    # UPDATE
    # =================================
    def update(self):

        return self.evolve()

    # =================================
    # EVOLVE
    # =================================
    def evolve(self):

        observer = self_observer.report()

        evolution = evolve_system()

        suggestions = (

            self_rewriter

            .generate_rewrite_suggestions()

        )

        self.last_report = {

            "timestamp":

                datetime.now().isoformat(),

            "observer":

                observer,

            "evolution":

                evolution,

            "rewrite_suggestions":

                suggestions

        }

        return self.last_report

    # =================================
    # REPORT
    # =================================
    def report(self):

        return {

            "evolution":

                self.last_report

        }

    # =================================
    # RESET
    # =================================
    def reset(self):

        self.last_report = None


# =================================
# SINGLETON
# =================================
evolution_cycle = EvolutionCycle()