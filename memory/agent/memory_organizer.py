from memory.agent.memory_cluster import cluster_memory
from memory.agent.memory_cleaner import clean_memory
from memory.agent.memory_weight import apply_memory_decay


# =========================
# ORQUESTRADOR DE MEMÓRIA
# =========================
def organize_memory_cycle():

    # 1. decaimento natural
    remaining = apply_memory_decay()

    # 2. limpeza de ruído
    cleaned = clean_memory()

    # 3. clusterização
    clusters = cluster_memory()

    return {
        "remaining": remaining,
        "cleaned": cleaned,
        "clusters": clusters
    }
