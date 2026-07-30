# =========================
# 🧠 INTENT CLASSIFIER (V1)
# =========================

def classify_intent(text: str):

    text = text.lower().strip()

    # =========================
    # SECURITY
    # =========================
    if any(x in text for x in [
        "shutdown",
        "format",
        "rm -rf",
        "diskpart"
    ]):
        return "security_block"

    # =========================
    # TERMINAL
    # =========================
    if any(x in text for x in [
        "echo",
        "ls",
        "dir",
        "cd",
        "mkdir",
        "python",
        "cmd"
    ]):
        return "terminal"

    # =========================
    # NETWORK
    # =========================
    if any(x in text for x in [
        "ping",
        "ip",
        "rede",
        "wifi",
        "network"
    ]):
        return "network"

    # =========================
    # HERMES / SYSTEM / OS
    # =========================
    if any(x in text for x in [
        "arquivo",
        "linux",
        "wsl",
        "processo",
        "esp32",
        "arduino",
        "raspberry"
    ]):
        return "hermes"

    # =========================
    # MEMORY QUERIES
    # =========================
    if any(x in text for x in [
        "projetos",
        "preferencias",
        "memoria",
        "status"
    ]):
        return "memory_query"

    # =========================
    # PROJECT SEMANTIC
    # =========================
    if any(x in text for x in [
        "projeto",
        "sobre",
        "resumo",
        "histórico",
        "historico"
    ]):
        return "project_query"

    # =========================
    # DEFAULT
    # =========================
    return "llm"
