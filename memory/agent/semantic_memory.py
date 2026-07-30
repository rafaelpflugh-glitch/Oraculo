import math
from memory.agent.memory_store import load_memory


# =========================
# EMBEDDING SIMPLES (MOCK INICIAL)
# =========================
def simple_embed(text: str):

    """
    Placeholder semântico.
    Futuro: Ollama / sentence-transformers / OpenAI embeddings
    """

    text = text.lower()

    vector = {}

    for word in text.split():

        vector[word] = vector.get(word, 0) + 1

    return vector


# =========================
# SIMILARIDADE COSSENO SIMPLES
# =========================
def cosine_similarity(vec1: dict, vec2: dict):

    all_keys = set(vec1.keys()) | set(vec2.keys())

    dot = 0
    norm_a = 0
    norm_b = 0

    for k in all_keys:

        a = vec1.get(k, 0)
        b = vec2.get(k, 0)

        dot += a * b
        norm_a += a * a
        norm_b += b * b

    if norm_a == 0 or norm_b == 0:

        return 0

    return dot / (math.sqrt(norm_a) * math.sqrt(norm_b))


# =========================
# BUSCA SEMÂNTICA
# =========================
def retrieve_semantic_memory(query: str, limit: int = 5):

    memory = load_memory()

    short_term = memory.get("short_term", [])

    if not short_term:

        return []

    query_vec = simple_embed(query)

    scored = []

    for msg in short_term:

        text = str(msg.get("user", "")) + " " + str(msg.get("assistant", ""))

        msg_vec = simple_embed(text)

        score = cosine_similarity(query_vec, msg_vec)

        scored.append((score, msg))

    scored.sort(key=lambda x: x[0], reverse=True)

    return [m for s, m in scored if s > 0][:limit]
