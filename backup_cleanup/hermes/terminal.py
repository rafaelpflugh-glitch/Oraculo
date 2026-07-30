import subprocess

from hermes.smart_output import smart_summarize


# =========================
# TERMINAL EXECUTOR
# =========================
def execute_terminal(command):

    try:

        result = subprocess.check_output(

            command,
            shell=True,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="ignore"

        )

        return smart_summarize(command, result)

    except Exception as e:

        return f"Erro no terminal: {str(e)}"
