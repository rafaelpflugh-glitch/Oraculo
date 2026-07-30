from hermes.safe_terminal import execute_safe_terminal
from hermes.skills.system_skill import run_system_skill
from hermes.skills.network_skill import run_network_skill
from hermes.intent_parser import parse_intent


# =========================
# 🧠 HERMES SKILL MANAGER
# =========================
def execute_skill(user_message):

    try:
        intent = parse_intent(user_message)
    except Exception:
        intent = {"type": "unknown"}

    # =========================
    # TERMINAL (PRIORIDADE ALTA)
    # =========================
    if intent.get("type") == "terminal" and "command" in intent:

        return execute_safe_terminal(intent["command"])

    text = user_message.lower()

    # =========================
    # SYSTEM SKILL
    # =========================
    system_keywords = ["cpu", "memoria", "sistema", "pc"]

    if any(x in text for x in system_keywords):
        return run_system_skill(text)

    # =========================
    # NETWORK SKILL
    # =========================
    network_keywords = ["ip", "rede", "internet", "ping"]

    if any(x in text for x in network_keywords):
        return run_network_skill(text)

    # =========================
    # FALLBACK
    # =========================
    return None
