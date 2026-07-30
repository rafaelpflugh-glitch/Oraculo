from core.distributed.agent_cluster import AgentCluster


# =========================
# AGENT FACTORY EVOLUTIONARY CORE
# =========================
class AgentFactory:

    def __init__(self, cluster: AgentCluster):

        self.cluster = cluster
        self.generated_count = 0

    # =========================
    # CRIA NOVO AGENTE DINÂMICO
    # =========================
    def create_agent(self, name, behavior):

        self.cluster.register(name, behavior)

        self.generated_count += 1

        print(f"[FACTORY] Novo agente criado: {name}")

    # =========================
    # AUTO DETECÇÃO DE NECESSIDADE
    # =========================
    def analyze_and_expand(self, signal):

        signal = signal.lower()

        # =========================
        # DETECTA NECESSIDADE DE NOVO AGENTE
        # =========================
        if "parse" in signal:

            self.create_agent(
                "parser_agent",
                lambda msg: f"[parser] {msg}"
            )

        elif "vision" in signal:

            self.create_agent(
                "vision_agent",
                lambda msg: f"[vision] {msg}"
            )

        elif "reason" in signal:

            self.create_agent(
                "reasoning_agent",
                lambda msg: f"[reason] {msg}"
            )

        return {
            "status": "checked",
            "generated": self.generated_count
        }
