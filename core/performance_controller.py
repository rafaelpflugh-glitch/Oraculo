# =========================
# ⚡ ORÁCULO PERFORMANCE CONTROLLER
# DECISÃO ANTECIPADA DE ROTA
# =========================

from core.response_cache import get_cached_response
from core.fast_router import fast_route
from core.intent_engine import classify_intent


# =========================
# DECIDE PATH (CÉREBRO RÁPIDO)
# =========================
def decide_path(user_message):

    text = user_message.lower().strip()

    # =========================
    # CACHE CHECK (ULTRA RÁPIDO)
    # =========================
    cached = get_cached_response(user_message)

    if cached:

        return {
            "path": "cache",
            "intent": "cached",
            "data": cached
        }


    # =========================
    # FAST PATH CHECK
    # =========================
    fast_result = fast_route(user_message)

    if fast_result:

        return {
            "path": "fast",
            "intent": "fast",
            "data": fast_result
        }


    # =========================
    # LIGHT INTENT CLASSIFICATION
    # =========================
    intent_ranking = classify_intent(user_message)

    intent = intent_ranking[0][0] if intent_ranking else "unknown"


    # =========================
    # HANDLER PRIORITY MAP
    # =========================
    handler_light_intents = [
        "memory_query_projects",
        "memory_query_preferences",
        "memory_summary",
        "memory_status",
        "agent_identity",
        "system_status",
        "hermes"
    ]

    if intent in handler_light_intents:

        return {
            "path": "handler_light",
            "intent": intent,
            "data": None
        }


    # =========================
    # HERMES PRIORITY
    # =========================
    if intent == "hermes":

        return {
            "path": "hermes",
            "intent": intent,
            "data": None
        }


    # =========================
    # DEFAULT (LLM FALLBACK)
    # =========================
    return {
        "path": "llm",
        "intent": intent,
        "data": None
    }
