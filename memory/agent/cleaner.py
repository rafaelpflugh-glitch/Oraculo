# memory/agent/cleaner.py

from typing import Any

def clean_text(text: str) -> str:
    """
    Normaliza texto de entrada para memória e processamento.
    """

    if not isinstance(text, str):
        return ""

    return (
        text
        .strip()
        .lower()
        .replace("\n", " ")
        .replace("\t", " ")
    )


def truncate_text(text: str, max_length: int = 500) -> str:
    """
    Evita overflow de memória.
    """

    if len(text) <= max_length:
        return text

    return text[:max_length] + "..."