# =========================
# 🧠 ORÁCULO CORE LOOP ENGINE (FINAL)
# SISTEMA CENTRAL UNIFICADO DE CONSCIÊNCIA OPERACIONAL
# =========================

from core.performance_controller import decide_path
from core.fast_router import fast_route
from core.response_cache import get_cached_response

from memory.agent.memory_weight import add_memory, use_memory
from memory.agent.memory_router import process_memory
from memory.agent.semantic_memory import find_related_project

from memory.agent.learning.learning_core import learning_cycle
from memory.agent.learning.pattern_tracker import track_pattern

from core.event_bus import emit
from memory.agent.observability import log_observation
from memory.agent.decision_log import log_decision

from core.handler_registry import INTENT_HANDLERS
from core.plugin_manager import run_plugin
from integrations.hermes_adapter import run_hermes_skill

from core.context_engine import build_memory_context
from core.llm import call_llm
from core.response_builder import build_response


# =========================
# SAFE OBSERVABILITY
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
# 🧠 CORE LOOP (HEART OF ORÁCULO)
# =========================
def oraculo_core_loop(user_message, context=None):

    text = (user_message or "").lower().strip()

    # =========================
    # 0. GUARD
    # =========================
    if not text:

        return build_response(
            content="Digite algo para o ORÁCULO responder.",
            intent="empty",
            source="guard"
        )

    # =========================
    # 1. DECISION ENGINE
    # =========================
    try:
        decision = decide_path(user_message)
    except Exception:
        decision = {"path": None, "intent": "unknown", "data": None}
        observe(user_message, "decision_error")

    path = decision.get("path")
    intent = decision.get("intent", "unknown")
    data = decision.get("data")


    # =========================
    # 2. CACHE LAYER
    # =========================
    if path == "cache" and data:

        observe(user_message, "cache_hit")
        use_memory(user_message)

        emit("cache_hit", user_message)

        return build_response(
            content=data,
            intent=intent,
            source="cache",
            cached=True
        )


    # =========================
    # 3. FAST PATH
    # =========================
    if path == "fast" and data:

        observe(user_message, "fast_path")

        add_memory(user_message, data, mtype="fast")
        track_pattern(user_message, "fast")

        emit("fast_execution", user_message)

        return build_response(
            content=data,
            intent=intent,
            source="fast"
        )


    # =========================
    # 4. HANDLER PATH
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

            emit("handler_execution", intent)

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
    # 5. SEMANTIC MEMORY
    # =========================
    project = find_related_project(text)

    if project and any(
        k in text for k in ["continuar", "projeto", "resumo", "historico", "sobre"]
    ):

        observe(user_message, f"semantic:{project}")

        result = f"Projeto encontrado: {project}"

        process_memory(user_message, result)
        add_memory(project, result, mtype="semantic")
        track_pattern(user_message, "semantic")
        use_memory(project)

        emit("semantic_memory_hit", project)

        return build_response(
            content=result,
            intent="semantic",
            source="semantic_memory"
        )


    # =========================
    # 6. PLUGIN SYSTEM
    # =========================
    plugin_result = run_plugin(user_message)

    if plugin_result:

        observe(user_message, "plugin_execution")

        process_memory(user_message, plugin_result)
        add_memory(user_message, plugin_result, mtype="plugin")
        track_pattern(user_message, "plugin")

        emit("plugin_execution", user_message)

        return build_response(
            content=plugin_result,
            intent="plugin",
            source="plugin_system"
        )


    # =========================
    # 7. HERMES LAYER
    # =========================
    if path == "hermes" or intent == "hermes":

        hermes_response = run_hermes_skill(
            skill_name="auto",
            payload={"input": user_message}
        )

        process_memory(user_message, hermes_response)
        add_memory(user_message, hermes_response, mtype="hermes")
        track_pattern(user_message, "hermes")

        emit("hermes_execution", user_message)

        return build_response(
            content=hermes_response,
            intent="hermes",
            source="hermes"
        )


    # =========================
    # 8. LEARNING CYCLE (CÉREBRO SECUNDÁRIO)
    # =========================
    try:
        learning_result = learning_cycle()
        emit("learning_cycle_triggered", learning_result)
    except:
        learning_result = None


    # =========================
    # 9. LLM FALLBACK (ÚLTIMA CAMADA)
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

    add_memory(user_message, response, mtype="llm")
    track_pattern(user_message, "llm_fallback")

    emit("llm_execution", user_message)

    return build_response(
        content=response,
        intent=intent,
        source="llm"
    )
