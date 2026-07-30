from core.service_controller import controller
from ui.hotkeys import start_hotkeys
from core.stealth import enable_stealth
from core.watchdog import run_watchdog
import threading


def main():

    print("[ORÁCULO BOOT] iniciando sistema completo...")

    controller.start()

    enable_stealth()

    # hotkeys em thread separada
    threading.Thread(

        target=start_hotkeys,

        daemon=True

    ).start()

    # watchdog principal (bloqueia loop)
    run_watchdog()


if __name__ == "__main__":

    main()
