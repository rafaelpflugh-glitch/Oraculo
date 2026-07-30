from core.consciousness_engine import consciousness_engine
from core.self_model_engine import self_model_engine

from core.self_evolution_controller import (
    self_evolution_controller
)

from core.governor_layer import governor

from core.lifecycle.reflection_cycle import reflection_cycle


# ==================================
# METACOGNITION ENGINE
# (ORÁCULO - AUTO OBSERVAÇÃO DE SI MESMO)
# ==================================
class MetacognitionEngine:

    def __init__(self):

        self.last_state = {}

    # ==================================
    # ANALISAR PRÓPRIA MENTE
    # ==================================
    def analyze(self):

        consciousness = consciousness_engine.think()

        self_model = self_model_engine.build()

        reflection = reflection_cycle.report()

        evolution = {
            "pending_changes":
                len(
                    self_evolution_controller.pending_changes
                ),

            "applied_changes":
                len(
                    self_evolution_controller.applied_changes
                )
        }

        health = governor.report()

        # ==================================
        # METACOGNIÇÃO CENTRAL
        # ==================================
        meta_state = {

            "consciousness":
                consciousness,

            "self_model":
                self_model,

            "reflection":
                reflection,

            "evolution":
                evolution,

            "health":
                health,

            # ==================================
            # AUTO-AVALIAÇÃO DO SISTEMA
            # ==================================
            "meta_assessment":
                self._assess(consciousness, health, evolution)
        }

        self.last_state = meta_state

        return meta_state

    # ==================================
    # AUTO AVALIAÇÃO
    # ==================================
    def _assess(self, consciousness, health, evolution):

        score = 0.5

        # saúde do sistema influencia fortemente
        if health.get("health_score", 0) > 0.9:
            score += 0.3
        elif health.get("health_score", 0) < 0.7:
            score -= 0.3

        # evolução ativa indica aprendizado
        if evolution["pending_changes"] > 0:
            score += 0.1

        # consciência ativa melhora percepção
        if consciousness:
            score += 0.1

        # clamp
        score = max(0.0, min(1.0, score))

        return {

            "meta_cognition_score":
                round(score, 3),

            "state":
                "stable"
                if score > 0.8
                else "unstable"
                if score > 0.5
                else "critical"

        }

    # ==================================
    # REPORT
    # ==================================
    def report(self):

        return self.last_state


# ==================================
# SINGLETON
# ==================================
metacognition_engine = MetacognitionEngine()