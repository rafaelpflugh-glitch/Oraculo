import time
from memory.agent.memory_store import load_memory, save_memory


# =========================
# CONFIGURAÇÃO DE PESO
# =========================
DECAY_RATE = 0.98  # envelhecimento
BOOST_ON_USE = 1.10  # reforço quando usado


# =========================
# INICIALIZA PESO
# =========================
def ensure_weight(msg):

    if "weight" not in msg:

        msg["weight"] = 1.0

    if "last_access" not in msg:

        msg["last_access"] = time.time()

    return msg


# =========================
# REFORÇO DE USO
# =========================
def boost_memory(msg):

    msg = ensure_weight(msg)

    msg["weight"] *= BOOST_ON_USE

    msg["last_access"] = time.time()

    return msg


# =========================
# DECAY (ESQUECIMENTO NATURAL)
# =========================
def decay_memory(msg):

    msg = ensure_weight(msg)

    age = time.time() - msg["last_access"]

    msg["weight"] *= (DECAY_RATE ** (age / 60))  # decay por minuto

    return msg


# =========================
# APLICAÇÃO GLOBAL
# =========================
def apply_memory_decay():

    memory = load_memory()

    short = memory.get("short_term", [])

    updated = []

    for msg in short:

        msg = decay_memory(msg)

        if msg["weight"] > 0.1:

            updated.append(msg)

    memory["short_term"] = updated

    save_memory(memory)

    return len(updated)
