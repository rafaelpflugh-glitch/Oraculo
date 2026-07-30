import subprocess


def execute(payload):

    try:

        return subprocess.check_output(

            payload,

            shell=True,

            text=True,

            encoding="utf-8",

            errors="ignore"

        )[:4000]

    except Exception as e:

        return f"[ERROR] {e}"


def skill_definition():

    return {

        "name": "terminal_skill",

        "tags": ["terminal", "cmd"],

        "description": "Executa comandos locais"

    }
