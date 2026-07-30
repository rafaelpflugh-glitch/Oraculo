from core.memory_retriever import retrieve_relevant_memory
from memory.agent.semantic_memory import retrieve_semantic_memory
from memory.agent.long_term import get_long_term
from memory.agent.memory_store import load_memory


# =========================
# CONTEXT BUILDER INTELIGENTE
# =========================
def build_memory_context(user_message: str):

    # =========================
    # MEMÓRIA BASE
    # =========================
    try:
        memory = load_memory()
    except Exception:
        memory = {}

    # =========================
    # LONG TERM MEMORY
    # =========================
    try:
        long_term = get_long_term()
    except Exception:
        long_term = {}

    # =========================
    # 1. MEMÓRIA SEMÂNTICA
    # =========================
    try:
        semantic = retrieve_semantic_memory(user_message)
    except Exception:
        semantic = []

    # =========================
    # 2. MEMÓRIA BASE (fallback)
    # =========================
    try:
        short_term = retrieve_relevant_memory(user_message)
    except Exception:
        short_term = []

    # =========================
    # 3. FUSÃO INTELIGENTE
    # =========================
    merged = semantic + short_term

    return {

        "short_term": merged[:5],

        "long_term": long_term,

        "current_input": user_message

    }
