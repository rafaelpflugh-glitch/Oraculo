import time

from memory.agent.memory_store import load_memory, save_memory


# =====================================================
# CONFIGURAÇÃO
# =====================================================

DECAY_RATE = 0.98
BOOST_ON_USE = 1.10
MIN_WEIGHT = 0.1


# =====================================================
# GARANTE ESTRUTURA DE PESO
# =====================================================

def ensure_weight(msg):
    """
    Garante que uma memória possua os campos necessários
    para o sistema de pesos.
    """

    if "weight" not in msg:
        msg["weight"] = 1.0

    if "last_access" not in msg:
        msg["last_access"] = time.time()

    return msg


# =====================================================
# REFORÇO DE USO
# =====================================================

def boost_memory(msg):
    """
    Aumenta a importância de uma memória quando ela é utilizada.
    """

    msg = ensure_weight(msg)

    msg["weight"] *= BOOST_ON_USE
    msg["last_access"] = time.time()

    return msg


# =====================================================
# DECAY NATURAL
# =====================================================

def decay_memory(msg):
    """
    Reduz gradualmente o peso de uma memória conforme ela envelhece.
    """

    msg = ensure_weight(msg)

    now = time.time()
    age = max(0, now - msg["last_access"])

    minutes = age / 60

    msg["weight"] *= DECAY_RATE ** minutes

    return msg


# =====================================================
# APLICA DECAY GLOBAL
# =====================================================

def apply_memory_decay():
    """
    Aplica decay às memórias de curto prazo.
    """

    memory = load_memory()

    short = memory.get("short_term", [])

    updated = []

    for msg in short:

        if not isinstance(msg, dict):
            continue

        msg = decay_memory(msg)

        if msg["weight"] > MIN_WEIGHT:
            updated.append(msg)

    memory["short_term"] = updated

    save_memory(memory)

    return len(updated)


# =====================================================
# ADICIONA MEMÓRIA
# =====================================================

def add_memory(key, value=None, mtype="general"):
    """
    Adiciona uma memória ao armazenamento.

    Compatível com chamadas antigas do router:

        add_memory(text, response)
        add_memory(text, response, mtype="llm")
        add_memory(project, summary, mtype="project")
    """

    memory = load_memory()

    short = memory.setdefault("short_term", [])

    entry = {
        "key": str(key),
        "value": value,
        "type": mtype,
        "weight": 1.0,
        "last_access": time.time()
    }

    short.append(entry)

    memory["short_term"] = short

    save_memory(memory)

    return entry


# =====================================================
# USA / REFORÇA MEMÓRIA
# =====================================================

def use_memory(key):
    """
    Localiza uma memória pelo conteúdo da chave e reforça seu peso.

    Retorna a memória encontrada ou None.
    """

    memory = load_memory()

    short = memory.get("short_term", [])

    found = None

    for msg in short:

        if not isinstance(msg, dict):
            continue

        msg = ensure_weight(msg)

        if str(msg.get("key", "")) == str(key):

            boost_memory(msg)

            found = msg
            break

    if found is not None:
        memory["short_term"] = short
        save_memory(memory)

    return found


# =====================================================
# MEMÓRIAS MAIS IMPORTANTES
# =====================================================

def get_important(limit=5):
    """
    Retorna as memórias de maior peso.

    Usado pelo ORÁCULO CORE para construir contexto leve.
    """

    memory = load_memory()

    short = memory.get("short_term", [])

    prepared = []

    for msg in short:

        if not isinstance(msg, dict):
            continue

        msg = decay_memory(msg)

        prepared.append(msg)

    prepared.sort(
        key=lambda item: item.get("weight", 0),
        reverse=True
    )

    return prepared[:limit]