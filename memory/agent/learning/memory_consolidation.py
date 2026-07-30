# =========================
# 🧬 ORÁCULO MEMORY CONSOLIDATION ENGINE
# COMPRESSÃO DE EXPERIÊNCIA EM CONHECIMENTO
# =========================

import time
from collections import defaultdict

from memory.agent.memory_weight import MEMORY_WEIGHTS
from core.event_bus import emit


# =========================
# FIND DUPLICATES / PATTERNS
# =========================
def find_redundant_memories():

    groups = defaultdict(list)

    for k, v in MEMORY_WEIGHTS.items():

        key_type = v.get("type", "general")

        groups[key_type].append((k, v))

    return groups


# =========================
# CONSOLIDATE MEMORY CLUSTER
# =========================
def consolidate_cluster(cluster):

    if len(cluster) < 2:
        return None

    # pega o mais importante
    sorted_cluster = sorted(
        cluster,
        key=lambda x: x[1]["weight"],
        reverse=True
    )

    main = sorted_cluster[0]
    others = sorted_cluster[1:]

    consolidated_value = {
        "summary": main[1]["value"],
        "merged": [o[0] for o in others],
        "timestamp": time.time()
    }

    return main[0], consolidated_value


# =========================
# RUN CONSOLIDATION
# =========================
def run_consolidation():

    clusters = find_redundant_memories()

    created = []
    removed = []

    for ctype, cluster in clusters.items():

        result = consolidate_cluster(cluster)

        if not result:
            continue

        main_key, consolidated = result

        # substitui memória principal
        MEMORY_WEIGHTS[main_key]["value"] = consolidated
        MEMORY_WEIGHTS[main_key]["weight"] += 0.1

        # remove redundantes
        for k, _ in cluster:

            if k != main_key:

                removed.append(k)
                del MEMORY_WEIGHTS[k]

        created.append(main_key)

        emit("memory_consolidation", {
            "type": ctype,
            "kept": main_key,
            "removed": len(cluster) - 1
        })

    return {
        "status": "ok",
        "created": created,
        "removed": removed
    }


# =========================
# LIGHT AUTO HOOK
# =========================
def auto_consolidate():

    # roda leve (não bloqueia sistema)
    return run_consolidation()
