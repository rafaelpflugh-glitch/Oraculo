# =========================
# 🧠 ORÁCULO MEMORY WEIGHT SYSTEM (CORE UNIFICADO)
# =========================

import time

# memória principal
MEMORY_WEIGHTS = {}


# =========================
# ADD MEMORY
# =========================
def add_memory(key, value, mtype="general"):

    if not key:
        return

    MEMORY_WEIGHTS[key] = {
        "value": value,
        "weight": 0.5,
        "last_used": time.time(),
        "type": mtype
    }


# =========================
# UPDATE WEIGHT
# =========================
def update_weight(key, boost=0.1):

    if key not in MEMORY_WEIGHTS:
        return

    MEMORY_WEIGHTS[key]["weight"] = min(
        1.0,
        MEMORY_WEIGHTS[key]["weight"] + boost
    )


# =========================
# USE MEMORY
# =========================
def use_memory(key):

    if key not in MEMORY_WEIGHTS:
        return

    MEMORY_WEIGHTS[key]["last_used"] = time.time()

    update_weight(key, 0.05)


# =========================
# PATTERN TRACKING (UNIFICADO E ESTÁVEL)
# =========================
def track_pattern(user_message, intent):

    if not user_message:
        return None

    key = f"pattern:{intent}:{user_message[:60].strip().lower()}"

    if key not in MEMORY_WEIGHTS:

        MEMORY_WEIGHTS[key] = {
            "value": user_message,
            "weight": 0.3,
            "last_used": time.time(),
            "type": "pattern"
        }

    else:

        update_weight(key, 0.03)

        MEMORY_WEIGHTS[key]["last_used"] = time.time()

    return MEMORY_WEIGHTS[key]


# =========================
# GET IMPORTANT MEMORIES
# =========================
def get_important(limit=5):

    sorted_mem = sorted(
        MEMORY_WEIGHTS.items(),
        key=lambda x: x[1]["weight"],
        reverse=True
    )

    return sorted_mem[:limit]


# =========================
# DECAY SYSTEM (SAFE + CONTROLADO)
# =========================
def decay_memory(max_age=3600, decay_rate=0.01):

    now = time.time()
    to_delete = []

    for key, data in MEMORY_WEIGHTS.items():

        age = now - data.get("last_used", now)

        if age > max_age:

            data["weight"] -= decay_rate

            if data["weight"] <= 0:
                to_delete.append(key)

    for key in to_delete:
        del MEMORY_WEIGHTS[key]
