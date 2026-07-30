# =========================
# 🧠 INTENT REFLEX ENGINE
# ORÁCULO SELF-ADAPTIVE LAYER
# =========================

from memory.agent.learning.intent_tuner import analyze_patterns
from core.intent_engine import INTENTS, calculate_score


# =========================
# DYNAMIC WEIGHTS
# =========================
def build_dynamic_weights():

    pattern_data = analyze_patterns()

    weights = {}

    total = sum(pattern_data.values()) or 1

    for intent, count in pattern_data.items():

        weights[intent] = count / total

    return weights


# =========================
# ENHANCED SCORING
# =========================
def reflex_score(user_message, intent_name):

    base_keywords = INTENTS.get(intent_name, [])

    base_score = calculate_score(user_message, base_keywords)

    weights = build_dynamic_weights()

    weight_boost = weights.get(intent_name, 0)

    final_score = base_score + (weight_boost * 2)

    return final_score


# =========================
# REFLEX CLASSIFIER
# =========================
def classify_reflex_intent(user_message):

    results = []

    for intent in INTENTS.keys():

        score = reflex_score(user_message, intent)

        if score > 0:

            results.append((intent, score))

    results.sort(key=lambda x: x[1], reverse=True)

    if not results:

        return [("unknown", 0)]

    return results
