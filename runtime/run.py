from core.brain import get_response
from memory.agent.auto_skill_discovery import run_auto_discovery
from core.bootstrap_handlers import bootstrap_all


# =========================
# INIT ORÁCULO
# =========================
def init_oraculo():

    # registra handlers base
    bootstrap_all()

    # descobre skills/plugins automaticamente
    run_auto_discovery()


# =========================
# 🚀 ORÁCULO RUNTIME
# =========================
def main():

    init_oraculo()

    print("🧠 ORÁCULO ONLINE")
    print("Digite 'sair' para encerrar.\n")

    while True:

        user = input("👤 Você: ").strip()

        if user.lower() == "sair":
            break

        if not user:
            continue

        try:
            response = get_response(user)
            print(f"\n🧠 Oráculo: {response}\n")

        except Exception as e:
            print(f"\n❌ Erro no Oráculo: {e}\n")


# =========================
# START
# =========================
if __name__ == "__main__":
    main()
