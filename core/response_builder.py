# =========================
# 🧠 RESPONSE BUILDER CLEAN (STABLE CONTRACT)
# =========================

import time


def build_response(content, intent="unknown", source="llm", cached=False, metadata=None):

    if metadata is None:
        metadata = {}

    return {
        "timestamp": time.time(),
        "content": content,
        "intent": intent,
        "source": source,
        "cached": cached,
        "metadata": metadata
    }
