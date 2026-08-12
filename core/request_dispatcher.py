# =====================================================
# ORÁCULO
# Request Dispatcher
# Decide para onde a requisição será enviada
# =====================================================

from core.conversation_engine import conversation_engine
from core.conversation_handler import handle_conversation
from core.agent_core import run_agent


def dispatch(user_message: str, context=None):

    decision = conversation_engine.classify(user_message)

    if decision.mode == "conversation":

        return {

            "mode": "conversation",

            "decision": decision,

            "response": handle_conversation(user_message)

        }

    return {

        "mode": "agent",

        "decision": decision,

        "response": run_agent(

            goal=user_message,

            context=context or ""

        )

    }