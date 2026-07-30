from core.memory_context import build_memory_context
from core.realtime_router import realtime_route
from core.model_executor import execute_model
from core.skill_runner import run_skill
from core.decision_trace import log_decision

from core.response_memory import (
    get_previous_response,
    store_response
)


# =========================
# ORÁCULO ORCHESTRATOR
# =========================
def process_input(user_input: str):

    # =========================
    # 0. RESPONSE CACHE (MEMÓRIA)
    # =========================
    try:

        previous = get_previous_response(user_input)

        if previous:

            print("[RESPONSE MEMORY HIT]")

            return previous

    except Exception as e:

        print(f"[RESPONSE MEMORY ERROR] {e}")

    # =========================
    # 1. MEMÓRIA CONTEXTUAL
    # =========================
    context = build_memory_context(user_input)

    # =========================
    # 2. DECISÃO (REALTIME ROUTER)
    # =========================
    try:

        provider = realtime_route(user_input)

        decision = {
            "skill": "llm",
            "provider": provider,
            "reason": "realtime routing decision"
        }

    except Exception as e:

        decision = {
            "skill": "llm",
            "provider": "qwen",
            "reason": f"router fallback: {e}"
        }

    # =========================
    # 3. EXECUÇÃO
    # =========================
    try:

        if decision["skill"] == "llm":

            result = execute_model(
                decision["provider"],
                user_input
            )

        else:

            result = run_skill(
                decision["skill"],
                user_input
            )

    except Exception as e:

        result = f"[ORCHESTRATOR ERROR] {e}"

    # =========================
    # 4. TRACE
    # =========================
    try:

        log_decision(
            user_input,
            decision,
            result
        )

    except Exception as e:

        print(f"[TRACE ERROR] {e}")

    # =========================
    # 5. RESPONSE MEMORY
    # =========================
    try:

        store_response(
            user_input,
            result
        )

    except Exception as e:

        print(f"[MEMORY STORE ERROR] {e}")

    return result
