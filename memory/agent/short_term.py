# memory/agent/short_term.py

from memory.agent.cleaner import clean_text


_short_term_buffer = []


def add_to_short_term(item: Any):
    """
    Armazena memória recente.
    """

    cleaned = clean_text(str(item))

    _short_term_buffer.append(cleaned)

    # mantém só últimos 20 eventos
    if len(_short_term_buffer) > 20:
        _short_term_buffer.pop(0)


def get_short_term():
    """
    Retorna memória recente.
    """

    return _short_term_buffer


def clear_short_term():
    """
    Limpa memória recente.
    """

    _short_term_buffer.clear()