# =====================================================
# ORÁCULO
# Conversation Handler
# =====================================================

from core.self_improvement_loop import run_self_improvement_cycle


def handle_conversation(user_message: str):

    result = run_self_improvement_cycle(user_message)

    return result