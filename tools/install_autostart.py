import os
import sys
import subprocess


# =========================
# AUTO START INSTALLER
# =========================
def install():

    python = sys.executable

    script = os.path.abspath(

        "C:\\ORACULO\\boot\\autostart.py"

    )

    task_name = "ORACULO_SYSTEM"


    cmd = [

        "schtasks",

        "/Create",

        "/SC", "ONLOGON",

        "/TN", task_name,

        "/TR", f'"{python}" "{script}"',

        "/RL", "HIGHEST",

        "/F"

    ]

    print("[ORÁCULO] criando tarefa de auto-start...")

    subprocess.run(" ".join(cmd), shell=True)

    print("[ORÁCULO] AUTO-START INSTALADO COM SUCESSO")


if __name__ == "__main__":

    install()
