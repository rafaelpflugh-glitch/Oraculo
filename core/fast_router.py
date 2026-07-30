# =========================
# ⚡ FAST ROUTER (ORÁCULO)
# =========================

from core.intent_handlers import INTENT_HANDLERS


# respostas instantâneas (SEM LLM)
FAST_RESPONSES = {

    "quem é você": "Sou o ORÁCULO 🤖",
    "quem eh voce": "Sou o ORÁCULO 🤖",

    "status do sistema": "✔ ORÁCULO online e operacional",
    "status do oraculo": "✔ ORÁCULO online e operacional",

}


# =========================
# FAST CHECK
# =========================
def fast_route(user_message: str):

    text = user_message.lower().strip()

    # 1. resposta instantânea
    if text in FAST_RESPONSES:
        return FAST_RESPONSES[text]

    # 2. handler direto (sem intenção complexa)
    for intent, handler in INTENT_HANDLERS.items():

        if intent in text:

            try:
                return handler(user_message, None)
            except:
                return None

    return None
