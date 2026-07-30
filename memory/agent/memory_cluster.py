from memory.agent.memory_store import load_memory, save_memory
from core.memory_retriever import score_message


# =========================
# AGRUPA MEMÓRIAS SEMELHANTES
# =========================
def cluster_memory(threshold: float = 2):

    memory = load_memory()

    short_term = memory.get("short_term", [])

    clusters = []

    used = set()

    for i, msg_a in enumerate(short_term):

        if i in used:

            continue

        cluster = [msg_a]

        used.add(i)

        for j, msg_b in enumerate(short_term):

            if j in used:

                continue

            # similaridade simples via score
            score = score_message(msg_a, msg_b.get("user", ""))

            if score >= threshold:

                cluster.append(msg_b)

                used.add(j)

        clusters.append(cluster)

    memory["clusters"] = clusters

    save_memory(memory)

    return len(clusters)
