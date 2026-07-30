from core.router_master import route_master


# =========================
# PALAVRAS-CHAVE
# =========================
SYSTEM_COMMANDS = [
    "echo",
    "cmd",
    "dir",
    "ls",
    "ping"
]


# =========================
# ROUTER
# =========================
def route_llm(context):

    user_input = (
        context["current_input"]
        if isinstance(context, dict)
        else str(context)
    )

    text = user_input.lower()

    # =========================
    # TERMINAL / SISTEMA
    # =========================
    if any(word in text for word in SYSTEM_COMMANDS):

        return {

            "skill": "terminal_skill",

            "provider": "local",

            "reason": "system command detected",

            "confidence": 0.95

        }

    # =========================
    # LLM
    # =========================
    provider = route_master(user_input)

    return {

        "skill": "llm",

        "provider": provider,

        "reason": f"auto router selected {provider}",

        "confidence": 0.90

    }
