# core/wisdom_engine.py

from core.reflection_engine import (
    reflection_engine
)

from core.creativity_engine import (
    creativity_engine
)


# ==================================
# WISDOM ENGINE
# ==================================
class WisdomEngine:

    def __init__(self):

        self.principles = [

            "Passos pequenos são melhores.",
            "Priorizar estabilidade.",
            "Evitar complexidade desnecessária."

        ]

    # ==================================
    # UPDATE
    # ==================================
    def update(self):

        reflections = reflection_engine.report()

        ideas = creativity_engine.report()

        if ideas:

            self.principles.append(

                "Explorar soluções criativas."

            )

        self.principles = list(

            dict.fromkeys(

                self.principles

            )

        )

        return self.principles

    # ==================================
    # REPORT
    # ==================================
    def report(self):

        return {

            "principles": self.principles

        }


# ==================================
# SINGLETON
# ==================================
wisdom_engine = (
    WisdomEngine()
)