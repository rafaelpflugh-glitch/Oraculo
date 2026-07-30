from core.self_observer import self_observer
from core.system_evolver import evolve_system
from core.governor_layer import governor_layer


# =========================
# OPTIMIZER ENGINE
# =========================
class OptimizerEngine:

    def optimize(self):

        observer_report = self_observer.report()

        evolution_report = evolve_system()

        governor_report = governor_layer.report()

        actions = []

        # =========================
        # OBSERVER
        # =========================
        if observer_report["status"] == "DEGRADED":

            actions.append(

                "system_requires_attention"

            )

        # =========================
        # GOVERNOR
        # =========================
        if governor_report["system_state"] == "degraded":

            actions.append(

                "reduce_complexity"

            )

        # =========================
        # EVOLUTION
        # =========================
        for warning in evolution_report.get(

                "warnings",

                []):

            actions.append(

                warning

            )

        return {

            "actions": actions,

            "observer": observer_report,

            "governor": governor_report,

            "evolution": evolution_report

        }

    # =========================
    # REPORT
    # =========================
    def report(self):

        return self.optimize()


# =========================
# SINGLETON
# =========================
optimizer_engine = OptimizerEngine()