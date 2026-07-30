# core/central_loop.py

import json
import time
from pathlib import Path

from core.self_evolution_controller import (
    self_evolution_controller
)

from core.consciousness_engine import (
    consciousness_engine
)

from core.metacognition_engine import (
    metacognition_engine
)

from core.memory_consolidation_engine import (
    memory_consolidation_engine
)

from core.long_term_planner import (
    long_term_planner
)

from core.lifecycle.heartbeat import (
    heartbeat
)

from core.governor_layer import (
    governor
)

from core.lifecycle.goal_cycle import (
    goal_cycle
)

from core.lifecycle.memory_evolution import (
    memory_cycle
)

from core.lifecycle.semantic_cycle import (
    semantic_cycle
)

from core.lifecycle.reflection_cycle import (
    reflection_cycle
)

from core.lifecycle.personality_cycle import (
    personality_cycle
)

from core.lifecycle.identity_cycle import (
    identity_cycle
)

from core.lifecycle.episodic_cycle import (
    episodic_cycle
)

from core.lifecycle.maintenance_cycle import (
    maintenance_cycle
)


STATE_FILE = Path(
    "data/state/system_state.json"
)


# ==================================
# CENTRAL LOOP
# ==================================
class CentralLoop:

    def __init__(self):

        self.running = False

        self.last_state = {}

    # ==================================
    # PIPELINE COGNITIVO
    # ==================================
    def cycle(self):

        # 1
        hb = heartbeat()

        # 2
        gov = governor.report()

        # 3
        goals = goal_cycle.report()

        # 4
        memory = memory_cycle()

        # 5
        episodic = episodic_cycle.report()

        # 6
        memory_consolidation = (
            memory_consolidation_engine.run()
        )

        # 7
        semantic = (
            semantic_cycle.report()
        )

        # 8
        reflection = (
            reflection_cycle.report()
        )

        # 9
        personality = (
            personality_cycle.report()
        )

        # 10
        identity = (
            identity_cycle.report()
        )

        # 11
        maintenance = (
            maintenance_cycle.report()
        )

        # 12
        evolution = (
            self_evolution_controller.cycle()
        )

        # 13
        consciousness = (
            consciousness_engine.think()
        )

        # 14
        metacognition = (
            metacognition_engine.analyze()
        )

        # 15
        planner = (
            long_term_planner.plan()
        )

        # ==================================
        # STATE GLOBAL
        # ==================================
        state = {

            "heartbeat":
                hb,

            "governor":
                gov,

            "goals":
                goals,

            "memory":
                memory,

            "episodic":
                episodic,

            "memory_consolidation":
                memory_consolidation,

            "semantic":
                semantic,

            "reflection":
                reflection,

            "personality":
                personality,

            "identity":
                identity,

            "maintenance":
                maintenance,

            "evolution":
                evolution,

            "consciousness":
                consciousness,

            "metacognition":
                metacognition,

            "planner":
                planner

        }

        self.save_state(state)

        self.last_state = state

        return state

    # ==================================
    # SAVE STATE
    # ==================================
    def save_state(self, state):

        STATE_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            STATE_FILE,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                state,
                f,
                indent=2,
                ensure_ascii=False
            )

    # ==================================
    # RUN
    # ==================================
    def run(self):

        self.running = True

        print(
            "[CENTRAL LOOP] iniciado"
        )

        while self.running:

            try:

                self.cycle()

            except Exception as e:

                print(
                    f"[CENTRAL LOOP ERROR] {e}"
                )

            time.sleep(5)

    # ==================================
    # STOP
    # ==================================
    def stop(self):

        self.running = False


# ==================================
# SINGLETON
# ==================================
central_loop = (
    CentralLoop()
)