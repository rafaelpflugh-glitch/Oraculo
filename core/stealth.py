import os


# =========================
# STEALTH MODE
# =========================
def enable_stealth():

    try:

        import ctypes

        # esconde console (Windows)
        ctypes.windll.user32.ShowWindow(

            ctypes.windll.kernel32.GetConsoleWindow(),

            0

        )

        print("[ORÁCULO] STEALTH ATIVADO")

    except:

        print("[ORÁCULO] STEALTH não suportado neste ambiente")
