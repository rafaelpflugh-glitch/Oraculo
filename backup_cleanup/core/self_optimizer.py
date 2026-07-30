# =========================
# 🔥 ORÁCULO SELF OPTIMIZATION LOOP
# SISTEMA DE AUTO-EVOLUÇÃO CONTROLADA
# =========================

from core.event_bus import emit, get_events
from memory.agent.learning.learning_core import (
    get_learning_report,
    get_optimization_hints
)

from memory.agent.memory_weight import MEMORY_WEIGHTS, update_weight
from core.performance_controller import decide_path


# =========================
# RUN OPTIMIZATION CYCLE
# =========================
def run_optimization_cycle():

    report = get_learning_report()
    hints = get_optimization_hints()

    applied = []


    # =========================
    # INTENT BOOSTING
    # =========================
    for hint in hints:

        if hint["type"] == "intent_boost":

            intent = hint["target"]
            score = hint["score"]

            # simula ajuste de prioridade
            update_weight(intent, boost=min(score * 0.01, 0.2))

            applied.append({
                "action": "intent_boost",
                "target": intent,
                "value": score
            })

            emit("self_optimize", {
                "type": "intent_boost",
                "target": intent
            })


    # =========================
    # MEMORY OPTIMIZATION
    # =========================
    for hint in hints:

        if hint["type"] == "memory_boost":

            for k in MEMORY_WEIGHTS:

                update_weight(k, boost=0.02)

            applied.append({
                "action": "memory_boost",
                "reason": hint["reason"]
            })

            emit("self_optimize", {
                "type": "memory_boost"
            })


    # =========================
    # SYSTEM FEEDBACK LOOP
    # =========================
    emit("optimization_cycle", {
        "report": report,
        "applied": applied
    })

    return {
        "status": "ok",
        "applied": applied,
        "report": report
    }


# =========================
# LIGHTWEIGHT AUTO CHECK (HOOK)
# =========================
def auto_check(user_message):

    """
    Hook leve usado pelo router ou runtime
    sem travar performance.
    """

    decision = decide_path(user_message)

    # se sistema estiver "pesado", ativa otimização leve
    if decision.get("path") is None:

        return run_optimization_cycle()

    return None
