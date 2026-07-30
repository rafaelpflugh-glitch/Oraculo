import subprocess


# =========================
# NETWORK SKILL
# =========================
def run(payload):

    text = str(payload).lower().strip()

    if text.startswith("ping "):

        try:

            result = subprocess.check_output(

                text,

                shell=True,

                text=True,

                encoding="utf-8",

                errors="ignore"

            )

            return result[:4000]

        except Exception as e:

            return f"Erro: {e}"

    return None


# =========================
# META
# =========================
def skill_definition():

    return {

        "name": "network_skill",

        "tags": [

            "ping",

            "network",

            "internet"

        ],

        "description": "Diagnóstico de rede"

    }
