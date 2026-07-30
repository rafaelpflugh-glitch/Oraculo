from shell.think_engine import think

from shell.shell_commands import (
    cmd_status,
    cmd_goals,
    cmd_trace,
    cmd_memory,
    cmd_help
)

from core.service_controller import controller

from core.skill_runtime import (
    reload_all_skills,
    run_skill
)

from core.skill_creator import create_skill_from_text


# =========================
# INTENT ENGINE (NATURAL LANGUAGE)
# =========================
def parse_intent(text: str):

    t = text.lower()

    # =========================
    # CONTROLE SISTEMA
    # =========================
    if any(k in t for k in ["ligar", "start", "iniciar sistema"]):
        return "start"

    if any(k in t for k in ["parar", "stop", "desligar"]):
        return "stop"

    if "pausar" in t:
        return "pause"

    # =========================
    # STATUS
    # =========================
    if any(k in t for k in ["status", "como está", "estado do sistema"]):
        return "status"

    # =========================
    # GOALS
    # =========================
    if any(k in t for k in ["objetivos", "metas"]):
        return "goals"

    # =========================
    # MEMORY
    # =========================
    if any(k in t for k in ["memória", "lembra"]):
        return "memory"

    # =========================
    # TRACE
    # =========================
    if "trace" in t:
        return "trace"

    # =========================
    # HELP
    # =========================
    if any(k in t for k in ["ajuda", "help"]):
        return "help"

    # =========================
    # SKILL CREATION
    # =========================
    if "cria skill" in t or "create skill" in t:
        return "create_skill"

    # =========================
    # SKILL EXECUTION
    # =========================
    if "usar skill" in t or "run skill" in t:
        return "run_skill"

    # =========================
    # DEFAULT → IA (THINK)
    # =========================
    return "think"


# =========================
# SHELL PRINCIPAL
# =========================
def start_oraculo_os():

    print("\n==============================")
    print("ORÁCULO OS - MAGUS TECHNOMANCER")
    print("==============================\n")

    # 🔥 HOT RELOAD AO INICIAR
    try:
        reload_all_skills()
    except Exception:
        pass

    while True:

        user_input = input("ORACULO> ")

        intent = parse_intent(user_input)

        # =========================
        # CONTROLE DO SISTEMA
        # =========================
        if intent == "start":
            controller.start()
            print("\n[SISTEMA INICIADO]\n")

        elif intent == "stop":
            controller.stop()
            print("\n[SISTEMA PARADO]\n")

        elif intent == "pause":
            controller.pause()
            print("\n[SISTEMA PAUSADO]\n")

        # =========================
        # STATUS
        # =========================
        elif intent == "status":
            print("\n" + str(cmd_status()) + "\n")

        # =========================
        # GOALS
        # =========================
        elif intent == "goals":
            print("\n" + str(cmd_goals()) + "\n")

        # =========================
        # MEMORY
        # =========================
        elif intent == "memory":
            print("\n" + str(cmd_memory()) + "\n")

        # =========================
        # TRACE
        # =========================
        elif intent == "trace":
            print("\n" + str(cmd_trace()) + "\n")

        # =========================
        # HELP
        # =========================
        elif intent == "help":

            for item in cmd_help():
                print(item)

            print()

        # =========================
        # SKILL CREATION
        # =========================
        elif intent == "create_skill":

            result = create_skill_from_text(
                description=user_input,
                provider="hermes"
            )

            print("\n[SKILL CREATED]")
            print(result)
            print()

        # =========================
        # SKILL EXECUTION
        # =========================
        elif intent == "run_skill":

            skill_name = "auto_skill"

            result = run_skill(skill_name, user_input)

            print("\n[SKILL EXEC]")
            print(result)
            print()

        # =========================
        # THINK (IA NATIVA)
        # =========================
        else:

            response = think(user_input)

            print("\n" + response + "\n")
