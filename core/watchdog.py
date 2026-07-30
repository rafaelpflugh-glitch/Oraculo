import time
import subprocess
import os
import sys


# =========================
# ORÁCULO WATCHDOG
# =========================
class Watchdog:

    def __init__(self):

        self.script = "C:\\ORACULO\\boot\\autostart.py"

        self.python = sys.executable


    # =========================
    # START SYSTEM
    # =========================
    def start_system(self):

        print("[WATCHDOG] iniciando ORÁCULO...")

        return subprocess.Popen(

            [self.python, self.script],

            creationflags=subprocess.CREATE_NEW_CONSOLE

        )


    # =========================
    # MONITOR LOOP
    # =========================
    def monitor(self):

        process = self.start_system()

        while True:

            time.sleep(5)

            # verifica se morreu
            if process.poll() is not None:

                print("[WATCHDOG] ORÁCULO caiu. reiniciando...")

                process = self.start_system()


# =========================
# RUN WATCHDOG
# =========================
def run_watchdog():

    wd = Watchdog()

    wd.monitor()
