from core.event_bus import emit

from core.conversation_memory import build_context

from core.conversation_summary import load_summary

from core.memory_evolution import register_experience

from core.identity_versioning import get_current_identity

from core.personality_evolution import get_current_personality


# =========================
# MEMORY CONSOLIDATOR
# =========================
def consolidate_memory():

    print()

    print("[DREAM] consolidando memória...")

    # =========================
    # MEMÓRIA RECENTE
    # =========================
    recent_memory = build_context()

    # =========================
    # RESUMO
    # =========================
    summary = load_summary()

    # =========================
    # IDENTIDADE ATUAL
    # =========================
    identity = get_current_identity()

    # =========================
    # PERSONALIDADE ATUAL
    # =========================
    personality = get_current_personality()

    # =========================
    # EVENTOS
    # =========================
    emit(

        "memory_consolidated",

        {

            "memory_size": len(recent_memory),

            "summary_size": len(summary),

            "identity_version": identity.get(

                "version",

                "unknown"

            ),

            "personality_version": personality.get(

                "version",

                "unknown"

            )

        }

    )

    emit(

        "dream_cycle_finished"

    )

    print(

        "[DREAM] consolidação concluída"

    )

    print()
