# =========================
# 🧠 ORÁCULO CORE ORCHESTRATOR (OPTIMIZED + CLEAN)
# =========================

from core.performance_controller import decide_path
from core.fast_router import fast_route
from core.response_cache import get_cached_response

from memory.agent.learning.learning_core import get_learning_report
from memory.agent.memory_weight import get_important


# =========================
# DECISÃO GLOBAL DO SISTEMA
# =========================
def orchestrate(user_message):

    decision = decide_path(user_message)

    cache_hit = get_cached_response(user_message)
    fast_hit = fast_route(user_message)

    return {
        "path": decision.get("path"),
        "intent": decision.get("intent", "unknown"),
        "data": decision.get("data"),

        # 🧠 dados leves apenas (SEM side effects)
        "learning": get_learning_report(),
        "memory_priority": get_important(limit=3),

        # ⚡ hints booleanos (não executa nada pesado)
        "cache_hint": cache_hit is not None,
        "fast_hint": fast_hit is not None
    }


# =========================
# SCORE SYSTEM (LIGHTWEIGHT)
# =========================
def score_system_state(user_message):

    score = 0

    if get_cached_response(user_message):
        score += 3

    if fast_route(user_message):
        score += 2

    if get_important(3):
        score += 1

    return score
