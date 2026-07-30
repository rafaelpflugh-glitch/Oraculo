import keyboard

from core.event_bus import emit
from core.controller_listener import (
    start_controller_listener
)


# =========================
# HOTKEY SYSTEM
# =========================
def start_hotkeys():

    # inicia os listeners do controller
    start_controller_listener()

    print(

        "[ORÁCULO HOTKEYS ATIVADOS]"

    )


    # =========================
    # START
    # =========================
    keyboard.add_hotkey(

        "ctrl+alt+o",

        lambda: emit(

            "oraculo_start",

            {}

        )

    )


    # =========================
    # PAUSE
    # =========================
    keyboard.add_hotkey(

        "ctrl+alt+p",

        lambda: emit(

            "oraculo_pause",

            {}

        )

    )


    # =========================
    # GAME MODE
    # =========================
    keyboard.add_hotkey(

        "ctrl+alt+g",

        lambda: emit(

            "oraculo_game_mode",

            {}

        )

    )


    # =========================
    # STOP
    # =========================
    keyboard.add_hotkey(

        "ctrl+alt+x",

        lambda: emit(

            "oraculo_stop",

            {}

        )

    )


    print(

        "[CTRL+ALT+O] START"

    )

    print(

        "[CTRL+ALT+P] PAUSE"

    )

    print(

        "[CTRL+ALT+G] GAME MODE"

    )

    print(

        "[CTRL+ALT+X] STOP"

    )


    # mantém processo vivo
    keyboard.wait()
