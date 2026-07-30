# core/cognitive_ecosystem.py

from core.oraculo_brain import (
    oraculo_brain
)

from core.governance_engine import (
    governance_engine
)

from core.skill_auto_evolution import (
    skill_auto_evolution
)

from core.intelligent_tool_router import (
    intelligent_tool_router
)

from core.neural_skill_engine import (
    neural_skill_engine
)


class CognitiveEcosystem:

    def __init__(self):

        self.last_cycle = {}

    # =====================================
    # CYCLE
    # =====================================
    def cycle(self):

        brain = (

            oraculo_brain.cycle()

        )

        governance = (

            governance_engine.report()

        )

        evolution = (

            skill_auto_evolution.analyze()

        )

        tools = (

            intelligent_tool_router.report()

        )

        skills = (

            neural_skill_engine.report()

        )

        self.last_cycle = {

            "brain": brain,

            "governance": governance,

            "evolution": evolution,

            "tool_router": tools,

            "skills": skills

        }

        return self.last_cycle

    # =====================================
    # REPORT
    # =====================================
    def report(self):

        return self.last_cycle


cognitive_ecosystem = (

    CognitiveEcosystem()

)