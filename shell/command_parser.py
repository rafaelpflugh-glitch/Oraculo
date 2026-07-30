from core.service_controller import controller
from core.skill_lifecycle import skill_engine


# =========================
# INTENT DETECTOR
# SHELL NATURAL MODE
# =========================
def parse_command(text: str):

    if not text:

        return None


    cmd = text.lower().strip()


    # =========================
    # EXIT
    # =========================
    if cmd in ["exit", "quit", "sair"]:

        return "exit"


    # =========================
    # STATUS INTENT
    # =========================
    if any(word in cmd for word in [

        "status",
        "como está",
        "como esta",
        "estado",
        "rodando"

    ]):

        return "status"


    # =========================
    # HELP INTENT
    # =========================
    if any(word in cmd for word in [

        "help",
        "ajuda",
        "comandos"

    ]):

        return "help"


    # =========================
    # CONTROLLER INTENTS
    # =========================
    if any(word in cmd for word in [

        "ligar",
        "start",
        "ativar",
        "on"

    ]):

        return "start"


    if any(word in cmd for word in [

        "desligar",
        "parar",
        "stop",
        "off"

    ]):

        return "stop"


    if any(word in cmd for word in [

        "pausa",
        "pause"

    ]):

        return "pause"


    if any(word in cmd for word in [

        "jogo",
        "game",
        "game mode"

    ]):

        return "game_mode"


    # =========================
    # THINK INTENT (LINGUAGEM NATURAL)
    # =========================
    if any(word in cmd for word in [

        "quem",
        "o que",
        "o que é",
        "o que eh",
        "explique",
        "como funciona",
        "por que",
        "porque"

    ]):

        return "think"


    # =========================
    # SKILL CREATION INTENT
    # =========================
    if any(word in cmd for word in [

        "criar skill",
        "crie skill",
        "nova skill",
        "habilidade",
        "automatizar",
        "preciso de uma skill",
        "esp32",
        "arduino",
        "sensor",
        "serial"

    ]):

        return "create_skill"


    return None
