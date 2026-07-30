from core.self_observer import self_observer
from core.optimizer_engine import optimizer_engine
from core.system_evolver import evolve_system
from core.self_rewriter import self_rewriter


# =========================
# LIFECYCLE MANAGER
# =========================
class LifecycleManager:

    def __init__(self):

        self.phase = "awake"

    # =========================
    # DEFINE FASE ATUAL
    # =========================
    def set_phase(self, phase: str):

        self.phase = phase

    # =========================
    # CICLO DESPERTO
    # =========================
    def awake_cycle(self):

        return {

            "phase": "awake",

            "status": "running"

        }

    # =========================
    # CICLO DE REFLEXÃO
    # =========================
    def reflection_cycle(self):

        return self_observer.report()

    # =========================
    # CICLO DE OTIMIZAÇÃO
    # =========================
    def optimization_cycle(self):

        return optimizer_engine.report()

    # =========================
    # CICLO EVOLUTIVO
    # =========================
    def evolution_cycle(self):

        return evolve_system()

    # =========================
    # CICLO DE REESCRITA
    # =========================
    def rewrite_cycle(self):

        return self_rewriter.generate_rewrite_suggestions()

    # =========================
    # EXECUÇÃO COMPLETA
    # =========================
    def run_cycle(self):

        return {

            "phase": self.phase,

            "reflection":

                self.reflection_cycle(),

            "optimization":

                self.optimization_cycle(),

            "evolution":

                self.evolution_cycle(),

            "rewrite":

                self.rewrite_cycle()

        }


# =========================
# SINGLETON
# =========================
lifecycle_manager = LifecycleManager()