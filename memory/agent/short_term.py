# =====================================================
# ORÁCULO
# SHORT TERM MEMORY
# Memória de curto prazo da conversa
# =====================================================

from typing import Any

from memory.agent.cleaner import clean_text


# =====================================================
# BUFFER
# =====================================================

_short_term_buffer = []

MAX_SHORT_TERM_ITEMS = 20


# =====================================================
# ADD GENERIC ITEM
# =====================================================

def add_to_short_term(item: Any):
    """
    Armazena um item na memória de curto prazo.
    """

    cleaned = clean_text(str(item))

    if not cleaned:
        return

    _short_term_buffer.append(cleaned)

    if len(_short_term_buffer) > MAX_SHORT_TERM_ITEMS:

        del _short_term_buffer[
            0:len(_short_term_buffer) - MAX_SHORT_TERM_ITEMS
        ]


# =====================================================
# SAVE CONVERSATION TURN
# =====================================================

def save_short_term(user_message: Any, response: Any):
    """
    Compatibilidade com o memory_router.

    Armazena uma interação completa:

        usuário
        +
        resposta do ORÁCULO
    """

    user_text = clean_text(str(user_message))
    response_text = clean_text(str(response))

    if user_text:

        add_to_short_term(
            f"Usuário: {user_text}"
        )

    if response_text:

        add_to_short_term(
            f"ORÁCULO: {response_text}"
        )


# =====================================================
# GET
# =====================================================

def get_short_term():
    """
    Retorna uma cópia da memória recente.
    """

    return list(_short_term_buffer)


# =====================================================
# CLEAR
# =====================================================

def clear_short_term():
    """
    Limpa completamente a memória de curto prazo.
    """

    _short_term_buffer.clear()


# =====================================================
# REPORT
# =====================================================

def report():
    """
    Retorna informações básicas sobre a memória.
    """

    return {
        "items": len(_short_term_buffer),
        "limit": MAX_SHORT_TERM_ITEMS,
        "memory": get_short_term()
    }