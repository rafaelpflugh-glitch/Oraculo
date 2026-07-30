import os
import psutil


# =========================
# ORÁCULO SERVICE CONTROLLER
# =========================
class OraculoServiceController:

    def __init__(self):

        self.state = "OFF"


    # =========================
    # START
    # =========================
    def start(self):

        self.state = "ON"

        print("[ORÁCULO] ATIVADO")


    # =========================
    # STOP
    # =========================
    def stop(self):

        self.state = "OFF"

        print("[ORÁCULO] DESLIGADO")


    # =========================
    # PAUSE
    # =========================
    def pause(self):

        self.state = "PAUSE"

        print("[ORÁCULO] MODO PAUSA")


    # =========================
    # GAME MODE
    # =========================
    def game_mode(self):

        try:

            p = psutil.Process(os.getpid())

            p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)

            self.state = "GAME"

            print("[ORÁCULO] MODO JOGO ATIVADO (baixo consumo)")

        except Exception as e:

            print(f"[ERROR GAME MODE] {e}")


    # =========================
    # STATUS
    # =========================
    def status(self):

        return {

            "state": self.state,

            "pid": os.getpid()

        }


# =========================
# SINGLETON
# =========================
controller = OraculoServiceController()
