from core.runtime_core import start_runtime
import threading
import time


# =========================
# ORÁCULO CLI GENESIS
# =========================

def main():

    runtime = start_runtime()

    # inicia o sistema vivo em background
    runtime_thread = threading.Thread(
        target=runtime.run,
        daemon=True
    )

    runtime_thread.start()


    print("\n[ORÁCULO INICIADO]")
    print("Digite comandos (ou 'exit'):\n")


    while True:

        user_input = input(">>> ")


        if user_input.lower() in [
            "exit",
            "quit",
            "sair"
        ]:

            print("[ORÁCULO ENCERRANDO]")

            runtime.running = False
            break


        runtime.add_event(user_input)

        # aguarda processamento
        time.sleep(1)


if __name__ == "__main__":

    main()