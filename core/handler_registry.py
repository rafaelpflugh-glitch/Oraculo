# =========================
# 🧠 ORÁCULO HANDLER REGISTRY
# =========================

INTENT_HANDLERS = {}


def register_handler(intent_name, func):
    INTENT_HANDLERS[intent_name] = func


def get_handler(intent_name):
    return INTENT_HANDLERS.get(intent_name)


def execute_handler(intent_name, user_message, context=None):

    handler = get_handler(intent_name)

    if not handler:
        return None

    try:
        return handler(user_message, context)

    except Exception as e:
        return f"Handler error: {e}"


def register_handlers(mapping: dict):

    for intent, func in mapping.items():
        register_handler(intent, func)
