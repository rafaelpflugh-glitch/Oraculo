import time
from threading import Thread
from queue import Queue


# =========================
# AGENTE BASE
# =========================
class Agent:

    def __init__(self, name, handler):

        self.name = name
        self.handler = handler
        self.queue = Queue()
        self.alive = True

    def send(self, message):

        self.queue.put(message)

    def run(self):

        while self.alive:

            try:

                msg = self.queue.get(timeout=1)

                result = self.handler(msg)

                print(f"[{self.name}] {result}")

            except:

                continue


# =========================
# CLUSTER ORÁCULO
# =========================
class AgentCluster:

    def __init__(self):

        self.agents = {}

    def register(self, name, handler):

        agent = Agent(name, handler)

        self.agents[name] = agent

        Thread(target=agent.run, daemon=True).start()

        print(f"[CLUSTER] Agent {name} online")

    def send(self, agent_name, message):

        if agent_name in self.agents:

            self.agents[agent_name].send(message)


# =========================
# INICIALIZAÇÃO
# =========================
def start_cluster():

    cluster = AgentCluster()

    # =========================
    # AGENTE TERMINAL
    # =========================
    cluster.register(
        "terminal_agent",
        lambda msg: f"terminal -> {msg}"
    )

    # =========================
    # AGENTE MEMÓRIA
    # =========================
    cluster.register(
        "memory_agent",
        lambda msg: f"memory processed -> {msg}"
    )

    # =========================
    # AGENTE LLM
    # =========================
    cluster.register(
        "llm_agent",
        lambda msg: f"llm response -> {msg}"
    )

    return cluster
