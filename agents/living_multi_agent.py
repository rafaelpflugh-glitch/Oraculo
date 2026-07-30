# agents/living_multi_agent.py

from agents.multi_agent_system import (
    multi_agent_system
)


class LivingMultiAgent:

    def __init__(self):

        self.history = []

    # =====================================
    # PROCESS
    # =====================================
    def process(self, task):

        result = (

            multi_agent_system.broadcast(

                task

            )

        )

        consensus = (

            multi_agent_system.consensus(

                result

            )

        )

        self.history.append(

            consensus

        )

        return consensus

    # =====================================
    # REPORT
    # =====================================
    def report(self):

        return self.history


living_multi_agent = LivingMultiAgent()