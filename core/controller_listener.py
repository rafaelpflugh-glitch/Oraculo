from core.event_bus import subscribe
from core.service_controller import controller


# =========================
# EVENT → CONTROLLER
# =========================
def handle_start(event):

    controller.start()


def handle_pause(event):

    controller.pause()


def handle_game(event):

    controller.game_mode()


def handle_stop(event):

    controller.stop()


# =========================
# REGISTRA LISTENERS
# =========================
def start_controller_listener():

    subscribe(

        "oraculo_start",

        handle_start

    )

    subscribe(

        "oraculo_pause",

        handle_pause

    )

    subscribe(

        "oraculo_game_mode",

        handle_game

    )

    subscribe(

        "oraculo_stop",

        handle_stop

    )

    print(

        "[CONTROLLER LISTENER ONLINE]"

    )
