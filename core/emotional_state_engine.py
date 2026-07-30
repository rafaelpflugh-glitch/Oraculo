from core.governor_layer import governor
from core.self_evolution_controller import (
    self_evolution_controller
)

from core.lifecycle.goal_cycle import (
    goal_cycle
)


class EmotionalStateEngine:

    def __init__(self):

        self.current_state = "calm"

    # =================================
    # UPDATE
    # =================================
    def update(self):

        health = governor.system_health()

        goals = goal_cycle.report()

        pending = len(
            self_evolution_controller.pending_changes
        )

        score = health["health_score"]

        goal_count = goals.get(
            "count",
            0
        )

        if score < 0.5:

            state = "frustrated"

        elif pending > 20:

            state = "overloaded"

        elif goal_count > 8:

            state = "focused"

        elif score > 0.95:

            state = "confident"

        else:

            state = "calm"

        self.current_state = state

        return state

    # =================================
    # REPORT
    # =================================
    def report(self):

        return {

            "emotion":

                self.current_state

        }


# =================================
# SINGLETON
# =================================
emotional_state_engine = (
    EmotionalStateEngine()
)