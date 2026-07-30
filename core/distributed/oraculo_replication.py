from core.distributed.agent_cluster import AgentCluster
from core.distributed.agent_factory import AgentFactory


# =========================
# ORÁCULO REPLICATION ENGINE
# =========================
class OraculoReplicationEngine:

    def __init__(self, cluster: AgentCluster):

        self.cluster = cluster
        self.factory = AgentFactory(cluster)

        self.instances = []
        self.instance_count = 0

    # =========================
    # CRIA NOVA INSTÂNCIA DO ORÁCULO
    # =========================
    def spawn_instance(self, profile: dict):

        instance_id = f"oraculo_{self.instance_count}"

        def instance_behavior(message):

            # comportamento isolado
            if profile.get("mode") == "focused":

                return f"[{instance_id} FOCUSED] {message}"

            if profile.get("mode") == "creative":

                return f"[{instance_id} CREATIVE] {message}"

            return f"[{instance_id}] {message}"

        self.factory.create_agent(instance_id, instance_behavior)

        self.instances.append({
            "id": instance_id,
            "profile": profile
        })

        self.instance_count += 1

        print(f"[REPLICATION] Nova instância criada: {instance_id}")

        return instance_id

    # =========================
    # AUTO EXPANSÃO INTELIGENTE
    # =========================
    def evaluate_replication_need(self, signal: str):

        signal = signal.lower()

        # =========================
        # CASOS DE REPLICAÇÃO
        # =========================
        if "scale" in signal:

            return self.spawn_instance({"mode": "focused"})

        if "explore" in signal:

            return self.spawn_instance({"mode": "creative"})

        if "parallel" in signal:

            return self.spawn_instance({"mode": "balanced"})

        return None

    # =========================
    # ESTADO GLOBAL
    # =========================
    def status(self):

        return {

            "instances": len(self.instances),

            "details": self.instances

        }
