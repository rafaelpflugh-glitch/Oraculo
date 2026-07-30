from shell.think_engine import think
from shell.shell_commands import (
    cmd_status,
    cmd_goals,
    cmd_trace,
    cmd_memory,
    cmd_help
)

from core.service_controller import controller


# =========================
# INTENT PARSER SIMPLES
# =========================
def parse_natural(text: str):

    t = text.lower()

    # =========================
    # CONTROLE SISTEMA
    # =========================
    if any(k in t for k in ["ligar sistema", "start", "iniciar"]):
        return "start"

    if any(k in t for k in ["parar", "stop", "desligar"]):
        return "stop"

    if any(k in t for k in ["pausar"]):
        return "pause"

    # =========================
    # STATUS
    # =========================
    if any(k in t for k in ["status", "como está", "estado do sistema"]):
        return "status"

    # =========================
    # GOALS
    # =========================
    if any(k in t for k in ["objetivos", "metas", "goals"]):
        return "goals"

    # =========================
    # TRACE
    # =========================
    if any(k in t for k in ["trace", "rastrear", "log"]):
        return "trace"

    # =========================
    # MEMORY
    # =========================
    if any(k in t for k in ["memória", "lembra", "memory"]):
        return "memory"

    # =========================
    # HELP
    # =========================
    if any(k in t for k in ["ajuda", "help"]):
        return "help"

    # =========================
    # THINK (fallback IA)
    # =========================
    return "think"


# =========================
# SHELL PRINCIPAL
# =========================
def start_natural_shell():

    print("\n==============================")
    print("ORÁCULO SHELL - NATURAL MODE")
    print("==============================\n")

    while True:

        user_input = input("ORACULO> ")

        action = parse_natural(user_input)

        # =========================
        # CONTROLLER
        # =========================
        if action == "start":
            controller.start()
            print("\n[SISTEMA INICIADO]\n")

        elif action == "stop":
            controller.stop()
            print("\n[SISTEMA PARADO]\n")

        elif action == "pause":
            controller.pause()
            print("\n[SISTEMA PAUSADO]\n")

        # =========================
        # STATUS
        # =========================
        elif action == "status":
            print("\n" + str(cmd_status()) + "\n")

        # =========================
        # GOALS
        # =========================
        elif action == "goals":
            print("\n" + str(cmd_goals()) + "\n")

        # =========================
        # TRACE
        # =========================
        elif action == "trace":
            print("\n" + str(cmd_trace()) + "\n")

        # =========================
        # MEMORY
        # =========================
        elif action == "memory":
            print("\n" + str(cmd_memory()) + "\n")

        # =========================
        # HELP
        # =========================
        elif action == "help":

            for item in cmd_help():
                print(item)

            print()

        # =========================
        # THINK (IA)
        # =========================
        elif action == "think":

            response = think(user_input)

            print("\n" + response + "\n")
