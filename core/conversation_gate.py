# =====================================================
# CONVERSATION GATE
# Decide se uma entrada deve ser respondida diretamente
# ou se precisa do agente planejador.
# =====================================================

SIMPLE_MESSAGES = [

    "oi",
    "olá",
    "ola",
    "bom dia",
    "boa tarde",
    "boa noite",
    "beleza",
    "blz",
    "tudo bem",
    "como vai",
    "e aí",
    "e ai",
    "valeu",
    "obrigado",
    "brigado",
    "kkk",
    "kkkk",
    "rs",
    "rsrs"

]


def is_simple_conversation(text: str) -> bool:

    if not text:
        return True

    normalized = text.strip().lower()

    if normalized in SIMPLE_MESSAGES:
        return True

    if len(normalized.split()) <= 4:
        return True

    return False