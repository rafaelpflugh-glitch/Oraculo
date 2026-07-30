from core.runtime_core import start_runtime


# =========================
# ORÁCULO CLI
# =========================
def main():

    runtime = start_runtime()

    print("\n[ORÁCULO INICIADO]")
    print("Digite comandos (ou 'exit'):\n")

    while True:

        user_input = input(">>> ")

        if user_input.lower() in ["exit", "quit", "sair"]:

            print("[ORÁCULO ENCERRANDO]")
            runtime.running = False
            break

        # envia evento para o sistema vivo
        runtime.add_event(user_input)


# =========================
# START
# =========================
if __name__ == "__main__":

    main()
