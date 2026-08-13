from core.runtime_core import start_runtime


# =====================================================
# ORÁCULO CLI
#
# Interface de terminal do ORÁCULO.
#
# Fluxo:
#
# usuário
#   ↓
# main.py
#   ↓
# runtime
#   ↓
# router
#   ↓
# resposta
#
# A interface não conhece modelos, memória,
# Hermes ou skills.
# Essas responsabilidades pertencem ao núcleo.
# =====================================================


def main():

    runtime = start_runtime()

    print()
    print("[ORACULO INICIADO]")
    print("Digite comandos (ou 'exit' para sair).")
    print()

    while True:

        try:

            user_input = input(">>> ")

        except (KeyboardInterrupt, EOFError):

            print()
            print("[ORACULO ENCERRANDO]")

            runtime.stop()

            break

        user_input = user_input.strip()

        # =================================================
        # IGNORA ENTRADA VAZIA
        # =================================================

        if not user_input:

            continue

        # =================================================
        # ENCERRAMENTO
        # =================================================

        if user_input.lower() in {
            "exit",
            "quit",
            "sair"
        }:

            print("[ORACULO ENCERRANDO]")

            runtime.stop()

            break

        # =================================================
        # PROCESSAMENTO
        #
        # Nesta primeira versão não precisamos de uma
        # thread separada. Queremos confiabilidade antes
        # de paralelismo.
        # =================================================

        result = runtime.process_event(user_input)

        # =================================================
        # EXIBIÇÃO
        # =================================================

        runtime.display_result(result)


# =====================================================
# ENTRY POINT
# =====================================================

if __name__ == "__main__":

    main()