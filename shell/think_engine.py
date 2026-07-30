from core.conversation_memory import (
    add_exchange,
    build_context
)

from core.decision_engine import (
    make_decision,
    register_decision
)

# =========================
# CONTEXT CACHE
# =========================
from core.context_cache import (
    get_profile,
    get_summary
)

# =========================
# IDENTIDADE + PERSONALIDADE
# =========================
from core.identity_versioning import (
    get_current_identity
)

from core.personality_evolution import (
    get_current_personality
)

# =========================
# MEMÓRIA LONGA
# =========================
from memory.memory_search_engine import (
    search_memories
)

# =========================
# MEMÓRIA EPISÓDICA
# =========================
from memory.episodic_search_engine import (
    build_episodic_context
)

# =========================
# MEMÓRIA SEMÂNTICA
# =========================
from memory.semantic_memory import (
    load_semantic_memory
)

# =========================
# AUTO EPISODIC CAPTURE
# =========================
from memory.auto_episode_detector import (
    detect_episode
)

# =========================
# STREAM EXECUTOR
# =========================
from core.stream_executor import (
    stream_model
)


# =========================
# THINK ENGINE
# =========================
def think(question: str):

    # =========================
    # DECISÃO CENTRAL
    # =========================
    decision = make_decision(question)

    provider = decision.get(
        "provider",
        "hermes"
    )

    # =========================
    # IDENTIDADE
    # =========================
    identity = get_current_identity()

    # =========================
    # PERSONALIDADE
    # =========================
    personality = get_current_personality()

    # =========================
    # CONTEXTO ESTÁTICO
    # =========================
    profile = get_profile()

    summary = get_summary()

    # =========================
    # MEMÓRIA RECENTE
    # =========================
    recent_memory = build_context()

    # =========================
    # MEMÓRIA LONGA
    # =========================
    long_memories = search_memories(
        question,
        limit=5
    )

    long_memory_text = ""

    for item in long_memories:

        long_memory_text += (
            f"- {item.get('text', '')}\n"
        )

    # =========================
    # MEMÓRIA EPISÓDICA
    # =========================
    episodic_memory = build_episodic_context(
        question,
        limit=5
    )

    # =========================
    # MEMÓRIA SEMÂNTICA
    # =========================
    semantic_memory = load_semantic_memory()

    semantic_text = ""

    for key, value in semantic_memory.items():

        semantic_text += (
            f"{key}: {value}\n"
        )

    # =========================
    # PROMPT FINAL
    # =========================
    prompt = f"""
ORÁCULO (MVP EVOLUTIVO)

IDENTIDADE
{identity}

PERSONALIDADE
{personality}

PERFIL
{profile}

RESUMO
{summary}

MEMÓRIA RECENTE
{recent_memory}

MEMÓRIA DE LONGO PRAZO
{long_memory_text}

MEMÓRIA EPISÓDICA
{episodic_memory}

MEMÓRIA SEMÂNTICA
{semantic_text}

PERGUNTA
{question}

REGRAS:

- responda em português;
- seja direto por padrão;
- seja útil;
- explique apenas quando necessário;
- evite respostas excessivamente longas;
- nunca confunda ORÁCULO com Rafael;
- mantenha clareza e simplicidade;
"""

    # =========================
    # EXECUÇÃO
    # =========================
    try:

        answer = stream_model(
            provider,
            prompt
        )

    except Exception as e:

        return f"[STREAM ERROR] {str(e)}"

    # =========================
    # LOG DE DECISÃO
    # =========================
    try:

        register_decision(
            question,
            decision,
            answer
        )

    except Exception:
        pass

    # =========================
    # MEMÓRIA DE CONVERSA
    # =========================
    try:

        add_exchange(
            question,
            answer
        )

    except Exception:
        pass

    # =========================
    # AUTO EPISODIC CAPTURE
    # =========================
    try:

        detect_episode(
            question,
            answer
        )

    except Exception:
        pass

    # =========================
    # RESPOSTA FINAL
    # =========================
    return answer