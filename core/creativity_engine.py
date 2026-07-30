# core/creativity_engine.py

from memory.semantic_memory import (
    semantic_memory
)

from core.goal_manager import (
    load_goals
)

from core.dream_engine import (
    dream_engine
)

from core.imagination_engine import (
    imagination_engine
)


# ==================================
# CREATIVITY ENGINE
# ==================================
class CreativityEngine:

    def __init__(self):

        self.last_ideas = []

    # ==================================
    # GENERATE
    # ==================================
    def generate(self):

        ideas = []

        semantic = semantic_memory.load()

        goals = load_goals()

        dreams = dream_engine.generate()

        imagination = imagination_engine.generate()

        # sonhos
        ideas.extend(dreams)

        # imaginação
        ideas.extend(imagination)

        # metas
        for goal in goals:

            title = goal.get(
                "title",
                ""
            )

            ideas.append(

                f"Explorar novas soluções para {title}"

            )

        # conhecimento
        for key in semantic:

            ideas.append(

                f"Combinar conhecimento de {key}"

            )

        # remove repetidos
        ideas = list(

            dict.fromkeys(
                ideas
            )

        )

        self.last_ideas = ideas

        return ideas

    # ==================================
    # REPORT
    # ==================================
    def report(self):

        return {

            "ideas": self.last_ideas

        }


# ==================================
# SINGLETON
# ==================================
creativity_engine = (
    CreativityEngine()
)