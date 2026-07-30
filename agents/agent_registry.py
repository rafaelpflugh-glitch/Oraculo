# agents/agent_registry.py


# ==================================
# AGENT REGISTRY
# ==================================
class AgentRegistry:

    def __init__(self):

        self.agents = {}

    # ==================================
    # REGISTER
    # ==================================
    def register(

        self,

        name,

        agent

    ):

        self.agents[name] = agent

    # ==================================
    # GET
    # ==================================
    def get(

        self,

        name

    ):

        return self.agents.get(

            name

        )

    # ==================================
    # REPORT
    # ==================================
    def report(self):

        return list(

            self.agents.keys()

        )


# ==================================
# SINGLETON
# ==================================
agent_registry = AgentRegistry()