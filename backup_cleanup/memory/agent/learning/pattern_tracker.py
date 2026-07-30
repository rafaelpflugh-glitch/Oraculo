# =========================
# 🧠 PATTERN TRACKER (WRAPPER LIMPO)
# =========================

from memory.agent.memory_weight import track_pattern as core_track


def track_pattern(user_message, intent):
    """
    Wrapper do sistema de padrões.
    Agora delega tudo para memory_weight (cérebro real).
    """

    return core_track(user_message, intent)
