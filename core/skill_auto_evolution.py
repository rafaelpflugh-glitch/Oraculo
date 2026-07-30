# core/skill_auto_evolution.py

from core.neural_skill_engine import (
    neural_skill_engine
)


class SkillAutoEvolution:

    def __init__(self):

        self.proposals = []

    # =====================================
    # ANALYZE
    # =====================================
    def analyze(self):

        report = neural_skill_engine.report()

        for skill, info in report.items():

            if info["success"] > 20:

                proposal = {

                    "skill": skill,

                    "upgrade": True

                }

                self.proposals.append(proposal)

        return self.proposals

    # =====================================
    # REPORT
    # =====================================
    def report(self):

        return {

            "pending_proposals":

                len(self.proposals),

            "proposals":

                self.proposals

        }


skill_auto_evolution = SkillAutoEvolution()