# =========================
# 🧠 ORÁCULO LEARNING CORE FINAL
# SISTEMA DE ADAPTAÇÃO CONTROLADA
# =========================

import json
import os
import time

from core.event_bus import emit, get_events
from memory.agent.learning.pattern_tracker import load_patterns, suggest_intent_updates


# =========================
# STORAGE
# =========================
LEARNING_STATE_FILE = "memory/agent/learning/learning_state.json"


# =========================
# LOAD STATE
# =========================
def load_state():

    if not os.path.exists(LEARNING_STATE_FILE):
        return {
            "version": "1.0",
            "auto_tuning_enabled": True,
            "risk_level": "safe",
            "last_update": time.time(),
            "learning_score": 0
        }

    try:
        with open(LEARNING_STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


# =========================
# SAVE STATE
# =========================
def save_state(state):

    os.makedirs(os.path.dirname(LEARNING_STATE_FILE), exist_ok=True)

    state["last_update"] = time.time()

    with open(LEARNING_STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


# =========================
# LEARNING REPORT (USADO PELO ORCHESTRATOR)
# =========================
def get_learning_report():

    state = load_state()

    patterns = load_patterns()

    suggestions = suggest_intent_updates()

    return {
        "state": state,
        "pattern_count": len(patterns),
        "suggestions": suggestions,
        "events": len(get_events())
    }


# =========================
# SAFE OPTIMIZATION ENGINE
# =========================
def apply_safe_optimizations():

    state = load_state()

    suggestions = suggest_intent_updates()

    applied = []

    # ⚠️ NÃO REESCREVE CÓDIGO — só ajusta estado interno
    for s in suggestions:

        if s["confidence"] >= 10:

            applied.append(s["intent"])

            emit("learning_update", {
                "intent": s["intent"],
                "confidence": s["confidence"]
            })

            state["learning_score"] += 1

    state["learning_score"] = min(state["learning_score"], 100)

    save_state(state)

    return {
        "applied": applied,
        "state": state
    }


# =========================
# SELF CHECK (SEGURANÇA)
# =========================
def safety_check():

    state = load_state()

    events = get_events()

    risk = 0

    if len(events) > 100:
        risk += 1

    if state.get("learning_score", 0) > 80:
        risk += 1

    if risk >= 2:
        state["auto_tuning_enabled"] = False

        emit("safety_lock", "auto_learning_disabled")

    save_state(state)

    return {
        "risk": risk,
        "auto_tuning": state["auto_tuning_enabled"]
    }


# =========================
# MAIN ENTRY
# =========================
def learning_cycle():

    report = get_learning_report()

    safety = safety_check()

    if safety["auto_tuning"]:

        result = apply_safe_optimizations()

        emit("learning_cycle", result)

        return result

    return {
        "status": "locked",
        "reason": "safety_check_triggered"
    }
