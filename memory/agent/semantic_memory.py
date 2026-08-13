# =====================================================
# ORÁCULO
# SEMANTIC MEMORY
# Memória semântica e identificação de projetos
# =====================================================

import math

from memory.agent.memory_store import load_memory


# =====================================================
# PROJETOS CONHECIDOS
# =====================================================

PROJECT_KEYWORDS = {

    "oraculo": [
        "oraculo",
        "oráculo",
        "hermes",
        "ollama",
        "assistente",
        "ia local",
        "inteligencia artificial"
    ],

    "esp32": [
        "esp32",
        "esp8266"
    ],

    "arduino": [
        "arduino",
        "uno",
        "leonardo"
    ],

    "horta": [
        "horta",
        "hidroponia",
        "hidroponia",
        "cultivo",
        "grow",
        "dwc"
    ],

    "automacao": [
        "automacao",
        "automação",
        "automatizar",
        "automação pessoal"
    ],

    "fotografia": [
        "fotografia",
        "fotografia",
        "camera",
        "câmera",
        "canon",
        "foto"
    ],

    "musica": [
        "musica",
        "música",
        "guitarra",
        "violao",
        "violão",
        "amplificador",
        "pedal"
    ],

    "eletronica": [
        "eletronica",
        "eletrônica",
        "circuito",
        "arduino",
        "componente",
        "resistor",
        "capacitor",
        "transistor"
    ]
}


# =====================================================
# EMBEDDING SIMPLES
# =====================================================

def simple_embed(text: str):

    """
    Placeholder semântico local.

    Atualmente utiliza frequência de palavras.

    Futuramente poderá ser substituído por:
    - embeddings Ollama
    - sentence-transformers
    - outro mecanismo semântico local
    """

    text = str(text or "").lower()

    vector = {}

    for word in text.split():

        vector[word] = vector.get(word, 0) + 1

    return vector


# =====================================================
# SIMILARIDADE COSSENO
# =====================================================

def cosine_similarity(vec1: dict, vec2: dict):

    all_keys = set(vec1.keys()) | set(vec2.keys())

    dot = 0
    norm_a = 0
    norm_b = 0

    for key in all_keys:

        a = vec1.get(key, 0)
        b = vec2.get(key, 0)

        dot += a * b
        norm_a += a * a
        norm_b += b * b

    if norm_a == 0 or norm_b == 0:

        return 0

    return dot / (
        math.sqrt(norm_a)
        * math.sqrt(norm_b)
    )


# =====================================================
# BUSCA SEMÂNTICA
# =====================================================

def retrieve_semantic_memory(
    query: str,
    limit: int = 5
):

    memory = load_memory()

    short_term = memory.get(
        "short_term",
        []
    )

    if not short_term:

        return []

    query_vec = simple_embed(query)

    scored = []

    for message in short_term:

        text = (
            str(message.get("user", ""))
            + " "
            + str(message.get("assistant", ""))
        )

        message_vec = simple_embed(text)

        score = cosine_similarity(
            query_vec,
            message_vec
        )

        scored.append(
            (
                score,
                message
            )
        )

    scored.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        message
        for score, message in scored
        if score > 0
    ][:limit]


# =====================================================
# IDENTIFICAÇÃO DE PROJETO
# =====================================================

def find_related_project(
    text: str
):

    """
    Identifica se uma mensagem está relacionada
    a algum projeto conhecido do usuário.

    Retorna:
        nome do projeto
        ou None
    """

    text = str(text or "").lower().strip()

    if not text:

        return None

    best_project = None
    best_score = 0

    for project, keywords in PROJECT_KEYWORDS.items():

        score = 0

        for keyword in keywords:

            if keyword in text:

                score += 1

        if score > best_score:

            best_score = score
            best_project = project

    return best_project


# =====================================================
# PROJETO + MEMÓRIA SEMÂNTICA
# =====================================================

def get_related_memories(
    query: str,
    limit: int = 5
):

    """
    Retorna memórias semanticamente relacionadas
    à consulta.
    """

    return retrieve_semantic_memory(
        query=query,
        limit=limit
    )


# =====================================================
# REPORT
# =====================================================

def report():

    memory = load_memory()

    short_term = memory.get(
        "short_term",
        []
    )

    return {

        "status": "active",

        "engine": "simple_cosine",

        "short_term_entries": len(
            short_term
        ),

        "projects": list(
            PROJECT_KEYWORDS.keys()
        )

    }