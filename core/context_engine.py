# =====================================================
# ORÁCULO
# CONTEXT ENGINE
#
# Camada responsável por montar o contexto de memória
# utilizado pelo cérebro/router do ORÁCULO.
#
# IMPORTANTE:
# Este módulo deve ser leve e seguro.
# Não executa LLM.
# Não executa skills.
# Não toma decisões.
#
# Ele apenas reúne contexto disponível.
# =====================================================

from typing import Any, Dict, List


# =====================================================
# IMPORTS DE MEMÓRIA
#
# O projeto possui componentes de memória que podem
# evoluir independentemente.
#
# Os imports são protegidos para que a ausência de uma
# camada opcional de memória não impeça o ORÁCULO de
# iniciar.
# =====================================================

try:
    from memory.agent.memory_store import load_memory
except Exception:
    load_memory = None


# =====================================================
# CONTEXTO VAZIO
# =====================================================

def _empty_memory() -> Dict[str, Any]:

    return {
        "short_term": [],
        "long_term": [],
        "projects": [],
    }


# =====================================================
# CARREGAMENTO DE MEMÓRIA
# =====================================================

def _load_memory() -> Dict[str, Any]:

    if load_memory is None:
        return _empty_memory()

    try:

        memory = load_memory()

        if not isinstance(memory, dict):
            return _empty_memory()

        return memory

    except Exception:

        return _empty_memory()


# =====================================================
# NORMALIZAÇÃO
# =====================================================

def _normalize_items(value: Any) -> List[Any]:

    if value is None:
        return []

    if isinstance(value, list):
        return value

    return [value]


# =====================================================
# FORMATA ITEM DE MEMÓRIA
# =====================================================

def _format_memory_item(item: Any) -> str:

    if isinstance(item, dict):

        # Preferência por campos semânticos comuns.

        for key in (
            "content",
            "text",
            "message",
            "memory",
            "summary",
            "value",
        ):

            value = item.get(key)

            if value is not None:
                return str(value)

        return str(item)

    return str(item)


# =====================================================
# BUILD MEMORY CONTEXT
#
# API PRINCIPAL UTILIZADA PELO ROUTER.
# =====================================================

def build_memory_context() -> str:

    memory = _load_memory()

    short_term = _normalize_items(
        memory.get("short_term", [])
    )

    long_term = _normalize_items(
        memory.get("long_term", [])
    )

    projects = _normalize_items(
        memory.get("projects", [])
    )

    sections = []

    # =================================================
    # MEMÓRIA DE CURTO PRAZO
    # =================================================

    if short_term:

        sections.append(
            "=== MEMÓRIA DE CURTO PRAZO ==="
        )

        for item in short_term:

            sections.append(
                f"- {_format_memory_item(item)}"
            )

    # =================================================
    # MEMÓRIA DE LONGO PRAZO
    # =================================================

    if long_term:

        sections.append(
            "=== MEMÓRIA DE LONGO PRAZO ==="
        )

        for item in long_term:

            sections.append(
                f"- {_format_memory_item(item)}"
            )

    # =================================================
    # PROJETOS
    # =================================================

    if projects:

        sections.append(
            "=== PROJETOS ==="
        )

        for item in projects:

            sections.append(
                f"- {_format_memory_item(item)}"
            )

    # =================================================
    # CONTEXTO VAZIO
    # =================================================

    if not sections:

        return (
            "Nenhuma memória relevante disponível."
        )

    return "\n".join(sections)


# =====================================================
# BUILD CONTEXT
#
# Compatibilidade com a API anterior.
#
# Algumas partes antigas do ORÁCULO podem chamar
# build_context() em vez de build_memory_context().
# =====================================================

def build_context(
    user_message: str = ""
) -> str:

    memory_context = build_memory_context()

    sections = [
        memory_context,
        "",
        "=== MENSAGEM ATUAL ===",
        str(user_message),
    ]

    return "\n".join(sections)


# =====================================================
# REPORT
# =====================================================

def report() -> Dict[str, Any]:

    memory = _load_memory()

    return {
        "short_term": len(
            _normalize_items(
                memory.get("short_term", [])
            )
        ),
        "long_term": len(
            _normalize_items(
                memory.get("long_term", [])
            )
        ),
        "projects": len(
            _normalize_items(
                memory.get("projects", [])
            )
        ),
    }