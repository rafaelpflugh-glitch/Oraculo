import traceback

from shell.think_engine import think

from core.intent_parser import parse_intent
from core.system_status import get_status
from core.conversation_memory import build_context
from core.skill_creator import create_skill_from_text
from core.skill_runtime import run_skill


# =========================
# ORÁCULO UX SHELL 3.0
# LINGUAGEM NATURAL TOTAL
# =========================
def start_shell():

    print()
    print("==============================")
    print("ORÁCULO SHELL")
    print("LINGUAGEM NATURAL TOTAL")
    print("==============================")
    print()

    while True:

        try:

            question = input("ORACULO> ")

            # =========================
            # SAÍDA
            # =========================
            if question.lower() in ["exit", "sair"]:
                break

            # =========================
            # IGNORA VAZIO
            # =========================
            if question.strip() == "":
                continue

            # =========================
            # INTENÇÃO
            # =========================
            intent = parse_intent(question)

            action = intent.get("action", "think")

            # =========================
            # THINK
            # =========================
            if action == "think":

                # o stream_model já imprime
                think(question)

            # =========================
            # CREATE SKILL
            # =========================
            elif action == "create_skill":

                result = create_skill_from_text(
                    description=question,
                    provider="hermes"
                )

                print()
                print(result)
                print()

            # =========================
            # EXECUTE SKILL
            # =========================
            elif action == "execute":

                result = run_skill(
                    "auto_skill",
                    question
                )

                print()
                print(result)
                print()

            # =========================
            # STATUS
            # =========================
            elif action == "status":

                result = get_status()

                print()
                print(result)
                print()

            # =========================
            # MEMORY
            # =========================
            elif action == "memory":

                result = build_context()

                print()
                print(result)
                print()

            # =========================
            # FALLBACK
            # =========================
            else:

                think(question)

        except Exception:

            print()
            print("===== ERROR =====")
            traceback.print_exc()
            print()
