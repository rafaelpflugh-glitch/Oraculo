# =========================
# 🧠 ORÁCULO SELF REFLECTION ENGINE
# =========================

from core.event_bus import get_events, emit
from core.response_cache import get_cached_response
from core.fast_router import fast_route


# =========================
# ANALYZE SYSTEM STATE
# =========================
def analyze_state(user_message):

    cache_hit = bool(get_cached_response(user_message))
    fast_hit = bool(fast_route(user_message))

    return {
        "cache_efficiency": cache_hit,
        "fast_efficiency": fast_hit,
        "system_load": len(get_events())
    }


# =========================
# REFLECTION CYCLE
# =========================
def reflect(user_message, response):

    state = analyze_state(user_message)

    emit("reflection", {
        "input": user_message,
        "response": response,
        "state": state
    })

    # 🧠 auto feedback simples
    if not state["cache_efficiency"] and not state["fast_efficiency"]:
        emit("optimization_hint", "consider_cache_boost")

    return state
