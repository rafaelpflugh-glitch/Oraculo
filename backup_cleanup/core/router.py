# =========================
# 🧠 ORÁCULO ROUTER FINAL (STABLE CORE)
# =========================

from memory.agent.memory_router import process_memory
from memory.agent.observability import log_observation
from memory.agent.memory_query import get_project_summary

from memory.agent.semantic_memory import find_related_project

from memory.agent.memory_weight import add_memory, use_memory
from memory.agent.decision_log import log_decision

from integrations.hermes_adapter import run_hermes_skill

from core.llm import call_llm
from core.intent_engine import classify_intent
from core.plugin_manager import run_plugin
from core.context_engine import build_memory_context

from core.handler_registry import INTENT_HANDLERS

from core.response_cache import get_cached_response, set_cached_response

from memory.agent.learning.pattern_tracker import track_pattern

from core.response_builder import build_response

# ✅ CORREÇÃO REAL (AGORA EXISTE NO SEU PROJETO)
from core.performance_controller import decide_path


# =========================
# OBSERVABILITY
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
# ROUTER CORE
# =========================
def route_request(user_message, context=None):

    text = (user_message or "").lower().strip()

    # =========================
    # GUARD
    # =========================
    if not text:
        return build_response(
            content="Digite algo para o ORÁCULO responder.",
            intent="empty",
            source="guard"
        )

    # =========================
    # DECISION ENGINE (ORCHESTRATOR)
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
    # CACHE PATH
    # =========================
    if path == "cache" and data:

        observe(user_message, "cache_hit")
        use_memory(user_message)

        return build_response(
            content=data,
            intent=intent,
            source="cache",
            cached=True
        )


    # =========================
    # FAST PATH
    # =========================
    if path == "fast" and data:

        observe(user_message, "fast_path")

        set_cached_response(user_message, data)
        add_memory(user_message, data, mtype="fast")
        track_pattern(user_message, "fast")

        return build_response(
            content=data,
            intent=intent,
            source="fast"
        )


    # =========================
    # HANDLER PATH
    # =========================
    if path == "handler_light":

        handlers = INTENT_HANDLERS

        if intent in handlers:

            try:

                result = handlers[intent](user_message, context)

                observe(user_message, f"handler:{intent}")

                if result:

                    process_memory(user_message, result)
                    set_cached_response(user_message, result)
                    add_memory(user_message, result, mtype="handler")
                    track_pattern(user_message, intent)
                    use_memory(user_message)

                return build_response(
                    content=result,
                    intent=intent,
                    source="handler"
                )

            except Exception as e:

                observe(user_message, f"handler_error:{intent}")

                return build_response(
                    content=f"Erro handler: {e}",
                    intent=intent,
                    source="handler_error"
                )


    # =========================
    # SEMANTIC MEMORY
    # =========================
    project = find_related_project(text)

    if project and any(
        k in text for k in ["continuar", "projeto", "resumo", "historico", "sobre"]
    ):

        observe(user_message, f"semantic_project:{project}")

        summary = get_project_summary(project)

        final = summary if summary else f"Projeto encontrado: {project}"

        process_memory(user_message, final)
        set_cached_response(user_message, final)
        add_memory(project, final, mtype="project")
        track_pattern(user_message, "semantic_project")
        use_memory(project)

        return build_response(
            content=final,
            intent="semantic_project",
            source="semantic_memory"
        )


    # =========================
    # PLUGIN LAYER
    # =========================
    plugin_result = run_plugin(user_message)

    if plugin_result:

        process_memory(user_message, plugin_result)
        observe(user_message, "plugin_execution")

        set_cached_response(user_message, plugin_result)
        add_memory(user_message, plugin_result, mtype="plugin")
        track_pattern(user_message, "plugin")

        return build_response(
            content=plugin_result,
            intent="plugin",
            source="plugin_system"
        )


    # =========================
    # HERMES LAYER
    # =========================
    if path == "hermes" or intent == "hermes":

        hermes_response = run_hermes_skill(
            skill_name="auto",
            payload={"input": user_message}
        )

        process_memory(user_message, hermes_response)

        observe(user_message, "hermes_skill")

        set_cached_response(user_message, hermes_response)
        add_memory(user_message, hermes_response, mtype="hermes")
        track_pattern(user_message, "hermes")

        return build_response(
            content=hermes_response,
            intent="hermes",
            source="hermes"
        )


    # =========================
    # LLM FALLBACK
    # =========================
    memory_context = build_memory_context()

    full_input = f"""
MEMÓRIA:
{memory_context}

USUÁRIO:
{user_message}
"""

    response = call_llm(full_input)

    process_memory(user_message, response)

    observe(user_message, "llm_fallback")

    set_cached_response(user_message, response)
    add_memory(user_message, response, mtype="llm")
    track_pattern(user_message, "llm_fallback")

    return build_response(
        content=response,
        intent=intent,
        source="llm"
    )
