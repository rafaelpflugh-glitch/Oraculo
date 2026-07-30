# =========================
# 🧠 ORÁCULO ROUTER FINAL (FAST MODE FIXED + CLEAN ARCH)
# =========================

from memory.agent.memory_router import process_memory
from memory.agent.observability import log_observation, log_decision

from memory.agent.memory_query import get_project_summary
from memory.agent.semantic_memory import find_related_project

from memory.agent.memory_weight import add_memory, use_memory

from integrations.hermes_adapter import run_hermes_skill

from core.llm import call_llm
from core.plugin_manager import run_plugin
from core.context_engine import build_memory_context

from core.handler_registry import INTENT_HANDLERS

from core.response_cache import get_cached_response, set_cached_response

from memory.agent.learning.pattern_tracker import track_pattern

from core.response_builder import build_response

from core.oraculo_core import orchestrate


# =========================
# OBSERVABILITY (SAFE)
# =========================
def observe(user_message, label):

    try:
        log_decision(user_message, label)
    except:
        pass

    try:
        log_observation(user_message, label)
    except:
        pass


# =========================
# FAST GREETINGS PATCH
# =========================
FAST_GREETINGS = {
    "oi", "olá", "ola", "hey", "hello",
    "bom dia", "boa tarde", "boa noite"
}


# =========================
# ROUTER CORE
# =========================
def route_request(user_message, context=None):

    text = (user_message or "").lower().strip()

    # =========================
    # 0. FAST GREETING (ULTRA LOW LATENCY)
    # =========================
    if text in FAST_GREETINGS:

        cached = get_cached_response(text)
        if cached:
            return build_response(
                content=cached,
                intent="greeting",
                source="fast_cache"
            )

        response = "Oi 👋"

        set_cached_response(text, response)
        add_memory(text, response, mtype="fast")
        track_pattern(text, "greeting")

        return build_response(
            content=response,
            intent="greeting",
            source="fast_mode"
        )

    # =========================
    # 1. GUARD
    # =========================
    if not text:
        return build_response(
            content="Digite algo para o ORÁCULO responder.",
            intent="empty",
            source="guard"
        )

    # =========================
    # 2. CACHE FIRST
    # =========================
    cached = get_cached_response(user_message)
    if cached:

        use_memory(user_message)

        return build_response(
            content=cached,
            intent="cache",
            source="cache_fast",
            cached=True
        )

    # =========================
    # 3. DECISION ENGINE
    # =========================
    try:
        decision = orchestrate(user_message)
    except Exception:
        observe(user_message, "decision_error")
        decision = {"path": None, "intent": "unknown", "data": None}

    path = decision.get("path")
    intent = decision.get("intent", "unknown")
    data = decision.get("data")

    # =========================
    # 4. FAST PATH
    # =========================
    if path == "fast" and data:

        add_memory(user_message, data, mtype="fast")
        track_pattern(user_message, "fast")

        set_cached_response(user_message, data)

        return build_response(
            content=data,
            intent=intent,
            source="fast"
        )

    # =========================
    # 5. HANDLER PATH
    # =========================
    if path == "handler_light" and intent in INTENT_HANDLERS:

        try:
            result = INTENT_HANDLERS[intent](user_message, context)

            observe(user_message, f"handler:{intent}")

            if result:
                process_memory(user_message, result)
                add_memory(user_message, result, mtype="handler")
                track_pattern(user_message, intent)
                use_memory(user_message)

                set_cached_response(user_message, result)

            return build_response(
                content=result,
                intent=intent,
                source="handler"
            )

        except Exception as e:

            return build_response(
                content=f"Erro handler: {e}",
                intent=intent,
                source="handler_error"
            )

    # =========================
    # 6. SEMANTIC MEMORY
    # =========================
    project = find_related_project(text)

    if project and any(
        k in text for k in ["continuar", "projeto", "resumo", "historico", "sobre"]
    ):

        summary = get_project_summary(project)
        final = summary if summary else f"Projeto encontrado: {project}"

        process_memory(user_message, final)
        add_memory(project, final, mtype="project")
        track_pattern(user_message, "semantic")
        use_memory(project)

        set_cached_response(user_message, final)

        return build_response(
            content=final,
            intent="semantic",
            source="semantic_memory"
        )

    # =========================
    # 7. PLUGIN LAYER
    # =========================
    plugin_result = run_plugin(user_message)

    if plugin_result:

        process_memory(user_message, plugin_result)
        add_memory(user_message, plugin_result, mtype="plugin")
        track_pattern(user_message, "plugin")

        set_cached_response(user_message, plugin_result)

        return build_response(
            content=plugin_result,
            intent="plugin",
            source="plugin_system"
        )

    # =========================
    # 8. HERMES LAYER
    # =========================
    if path == "hermes" or intent == "hermes":

        hermes_response = run_hermes_skill(
            skill_name="auto",
            payload={"input": user_message}
        )

        process_memory(user_message, hermes_response)
        add_memory(user_message, hermes_response, mtype="hermes")
        track_pattern(user_message, "hermes")

        set_cached_response(user_message, hermes_response)

        return build_response(
            content=hermes_response,
            intent="hermes",
            source="hermes"
        )

    # =========================
    # 9. LLM FALLBACK
    # =========================
    memory_context = build_memory_context()

    response = call_llm(f"""
MEMÓRIA:
{memory_context}

USUÁRIO:
{user_message}
""")

    process_memory(user_message, response)

    observe(user_message, "llm_fallback")

    add_memory(user_message, response, mtype="llm")
    track_pattern(user_message, "llm_fallback")

    set_cached_response(user_message, response)

    return build_response(
        content=response,
        intent=intent,
        source="llm"
    )
