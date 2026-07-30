# =========================
# 🧠 INTENT SCORE SYSTEM V1
# =========================

def score_intents(text: str):

    text = text.lower().strip()

    scores = {

        "security_block": 0.0,
        "terminal": 0.0,
        "network": 0.0,
        "hermes": 0.0,
        "memory_query": 0.0,
        "project_query": 0.0,
        "llm": 0.1  # default fallback

    }

    # =========================
    # SECURITY (máxima prioridade)
    # =========================
    if any(x in text for x in [
        "shutdown",
        "format",
        "rm -rf",
        "diskpart"
    ]):
        scores["security_block"] = 1.0
        return scores

    # =========================
    # TERMINAL
    # =========================
    terminal_keywords = [
        "echo", "ls", "dir", "cd",
        "mkdir", "python", "cmd"
    ]

    scores["terminal"] = sum(
        0.15 for x in terminal_keywords if x in text
    )

    # =========================
    # NETWORK
    # =========================
    network_keywords = [
        "ping", "ip", "wifi", "rede", "network"
    ]

    scores["network"] = sum(
        0.15 for x in network_keywords if x in text
    )

    # =========================
    # HERMES (sistema / hardware)
    # =========================
    hermes_keywords = [
        "arquivo",
        "linux",
        "wsl",
        "processo",
        "esp32",
        "arduino",
        "raspberry"
    ]

    scores["hermes"] = sum(
        0.2 for x in hermes_keywords if x in text
    )

    # =========================
    # MEMORY
    # =========================
    memory_keywords = [
        "memoria",
        "status",
        "projetos",
        "preferencias"
    ]

    scores["memory_query"] = sum(
        0.2 for x in memory_keywords if x in text
    )

    # =========================
    # PROJECTS (semântico leve)
    # =========================
    project_keywords = [
        "projeto",
        "sobre",
        "resumo",
        "histórico",
        "historico"
    ]

    scores["project_query"] = sum(
        0.2 for x in project_keywords if x in text
    )

    # =========================
    # NORMALIZAÇÃO
    # =========================
    for k in scores:

        if scores[k] > 1.0:
            scores[k] = 1.0

    return scores


# =========================
# GET BEST INTENT
# =========================
def get_best_intent(scores: dict):

    return max(scores, key=scores.get)
