# core/multi_agent_system.py

from typing import Dict, Any, List


# ==================================
# MULTI AGENT SYSTEM (LIVING ORACLE)
# ==================================
class MultiAgentSystem:

    def __init__(self):

        self.agents = {}

        self.agent_memory = {}

    # ==================================
    # REGISTER AGENT
    # ==================================
    def register_agent(
        self,
        name: str,
        agent: Any
    ):

        self.agents[name] = agent

        self.agent_memory[name] = []

    # ==================================
    # BROADCAST TASK
    # ==================================
    def broadcast(
        self,
        task: Dict[str, Any]
    ) -> Dict[str, Any]:

        results = {}

        for name, agent in self.agents.items():

            try:

                result = agent.execute(task)

                results[name] = result

                self.agent_memory[name].append(result)

            except Exception as e:

                results[name] = {

                    "error": str(e)

                }

        return results

    # ==================================
    # CONSENSUS DECISION
    # ==================================
    def consensus(self, results: Dict[str, Any]):

        valid = [

            r for r in results.values()

            if isinstance(r, dict) and "error" not in r

        ]

        return {

            "total_agents": len(results),

            "valid_responses": len(valid),

            "consensus_strength": len(valid) / max(1, len(results))

        }


# ==================================
# SINGLETON
# ==================================
multi_agent_system = MultiAgentSystem()