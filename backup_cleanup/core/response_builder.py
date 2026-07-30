# =========================
# 🧠 ORÁCULO RESPONSE BUILDER
# PADRÃO UNIFICADO DE SAÍDA
# =========================

import time


# =========================
# BUILD RESPONSE (PADRÃO ÚNICO)
# =========================
def build_response(
    content,
    intent="unknown",
    source="router",
    cached=False,
    metadata=None
):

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


# =========================
# FORMAT FOR CLI (USER VISÍVEL)
# =========================
def format_for_cli(response_dict):

    return response_dict["content"]


# =========================
# FORMAT FOR DEBUG (HUMANO + DEV)
# =========================
def format_debug(response_dict):

    return f"""
🧠 ORÁCULO RESPONSE DEBUG

INTENT: {response_dict['intent']}
SOURCE: {response_dict['source']}
CACHED: {response_dict['cached']}
TIME: {response_dict['timestamp']}

CONTENT:
{response_dict['content']}
""".strip()


# =========================
# SAFE WRAPPER
# =========================
def wrap_response(content, intent="unknown", source="router"):

    return build_response(
        content=content,
        intent=intent,
        source=source
    )
