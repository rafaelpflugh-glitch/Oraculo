# =========================
# 🧠 PATTERN TRACKER (FIXED CONTRACT)
# =========================

from collections import defaultdict

_patterns = defaultdict(int)


# =========================
# TRACK PATTERN
# =========================
def track_pattern(user_message, label=None):

    try:
        key = (label or "unknown").lower()
        _patterns[key] += 1
    except:
        pass


# =========================
# LOAD PATTERNS (MISSING FIX)
# =========================
def load_patterns():

    try:
        return dict(_patterns)
    except:
        return {}


# =========================
# INTENT SUGGESTION (REQUIRED BY learning_core)
# =========================
def suggest_intent_updates():

    try:

        patterns = load_patterns()

        if not patterns:
            return {}

        # pega padrões mais comuns
        sorted_patterns = sorted(
            patterns.items(),
            key=lambda x: x[1],
            reverse=True
        )

        return {
            "top_patterns": sorted_patterns[:5]
        }

    except:
        return {}
