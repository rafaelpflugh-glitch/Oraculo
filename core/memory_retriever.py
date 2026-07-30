from memory.agent.memory_store import load_memory


# =========================
# PESO + RELEVÂNCIA SIMPLES
# =========================
def score_message(msg: dict, query: str):

    text = (
        str(msg.get("user", "")) + " " +
        str(msg.get("assistant", ""))
    ).lower()

    score = 0

    query_words = query.lower().split()

    for word in query_words:

        if word in text:

            score += 1

    # =========================
    # FUTURO: INTEGRAÇÃO COM PESO REAL
    # =========================
    weight = msg.get("weight", 1.0)

    return score * weight


# =========================
# RETRIEVER INTELIGENTE
# =========================
def retrieve_relevant_memory(query: str, limit: int = 5):

    memory = load_memory()

    short_term = memory.get("short_term", [])

    if not short_term:

        return []

    scored = []

    for msg in short_term:

        score = score_message(msg, query)

        scored.append((score, msg))

    scored.sort(key=lambda x: x[0], reverse=True)

    # remove ruído absoluto
    filtered = [m for s, m in scored if s > 0]

    return filtered[:limit]
