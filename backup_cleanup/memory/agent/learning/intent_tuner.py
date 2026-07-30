# =========================
# 🧠 INTENT AUTO TUNER (FEEDBACK LOOP)
# =========================

import json
import os
from collections import defaultdict

PATTERN_FILE = "memory/agent/learning/patterns.json"


# =========================
# LOAD PATTERNS
# =========================
def load_patterns():

    if not os.path.exists(PATTERN_FILE):
        return {}

    try:
        with open(PATTERN_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


# =========================
# ANALYZE PATTERNS
# =========================
def analyze_patterns():

    patterns = load_patterns()

    intent_count = defaultdict(int)

    for key, count in patterns.items():

        try:
            intent = key.split(":")[0]
            intent_count[intent] += count
        except:
            continue

    return dict(intent_count)


# =========================
# SUGGEST INTENT IMPROVEMENTS
# =========================
def suggest_intent_updates():

    data = analyze_patterns()

    suggestions = []

    for intent, score in data.items():

        if score >= 5:

            suggestions.append({
                "intent": intent,
                "score": score,
                "action": "boost_priority"
            })

        elif score >= 2:

            suggestions.append({
                "intent": intent,
                "score": score,
                "action": "monitor"
            })

    return suggestions


# =========================
# GENERATE REPORT
# =========================
def generate_tuning_report():

    suggestions = suggest_intent_updates()

    if not suggestions:
        return "🟡 Nenhuma otimização necessária no momento"

    lines = []

    lines.append("🧠 INTENT TUNER REPORT\n")

    for s in suggestions:

        lines.append(
            f"- INTENT: {s['intent']} | SCORE: {s['score']} | ACTION: {s['action']}"
        )

    return "\n".join(lines)


# =========================
# SAFE ENTRYPOINT
# =========================
def run_intent_tuning():

    return generate_tuning_report()
