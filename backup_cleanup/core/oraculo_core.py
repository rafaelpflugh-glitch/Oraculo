# =========================
# 🧠 ORÁCULO CORE ORCHESTRATOR
# CÉREBRO DE COORDENAÇÃO GLOBAL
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

    learning = get_learning_report()
    memory_priority = get_important(limit=3)

    return {
        "path": decision.get("path"),
        "intent": decision.get("intent", "unknown"),
        "data": decision.get("data"),

        # 🧠 camada cognitiva extra
        "learning": learning,
        "memory_priority": memory_priority,

        # ⚡ hints de performance futura
        "cache_hint": get_cached_response(user_message),
        "fast_hint": fast_route(user_message)
    }


# =========================
# DECISION PRIORITY SCORE
# =========================
def score_system_state(user_message):

    score = 0

    if get_cached_response(user_message):
        score += 3

    if fast_route(user_message):
        score += 2

    if len(get_important(3)) > 0:
        score += 1

    return score
