# core/oraculo_brain.py

from datetime import datetime

from core.consciousness_engine import (
    consciousness_engine
)

from core.metacognition_engine import (
    metacognition_engine
)

from core.governance_engine import (
    governance_engine
)

from core.curiosity_engine import (
    curiosity_engine
)

from core.dream_engine import (
    dream_engine
)

from memory.episodic_core import (
    episodic_core
)

from memory.semantic_core import (
    semantic_core
)

from memory.knowledge_graph import (
    knowledge_graph
)

from agents.living_multi_agent import (
    living_multi_agent
)

from core.long_term_planner import (
    long_term_planner
)

from core.executive_function_engine import (
    executive_function_engine
)

from core.neural_skill_engine import (
    neural_skill_engine
)


# =====================================
# ORACULO BRAIN
# =====================================
class OraculoBrain:

    def __init__(self):

        self.last_cycle = {}

    # =====================================
    # COMPLETE THINKING CYCLE
    # =====================================
    def cycle(self):

        consciousness = (

            consciousness_engine.think()

        )

        metacognition = (

            metacognition_engine.analyze()

        )

        governance = (

            governance_engine.report()

        )

        curiosity = (

            curiosity_engine.generate()

        )

        dream = (

            dream_engine.dream()

        )

        episodic = (

            episodic_core.report()

        )

        semantic = (

            semantic_core.report()

        )

        graph = (

            knowledge_graph.report()

        )

        planner = (

            long_term_planner.build()

        )

        executive = (

            executive_function_engine.update()

        )

        skills = (

            neural_skill_engine.report()

        )

        agents = (

            living_multi_agent.report()

        )

        self.last_cycle = {

            "timestamp":

                str(

                    datetime.now()

                ),

            "consciousness":

                consciousness,

            "metacognition":

                metacognition,

            "governance":

                governance,

            "curiosity":

                curiosity,

            "dream":

                dream,

            "episodic":

                episodic,

            "semantic":

                semantic,

            "knowledge_graph":

                graph,

            "planner":

                planner,

            "executive":

                executive,

            "skills":

                skills,

            "agents":

                agents

        }

        return self.last_cycle

    # =====================================
    # REPORT
    # =====================================
    def report(self):

        return self.last_cycle


# =====================================
# SINGLETON
# =====================================
oraculo_brain = (

    OraculoBrain()

)