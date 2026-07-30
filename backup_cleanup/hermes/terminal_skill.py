import subprocess


# =========================
# TERMINAL SKILL
# =========================
def execute_terminal_skill(user_message):

    text = user_message.lower().strip()

    allowed = [

        "ipconfig",
        "tasklist",
        "systeminfo",
        "ping",
        "whoami"

    ]

    command_found = None

    for cmd in allowed:

        if text.startswith(cmd):

            command_found = text
            break

    if not command_found:

        return None

    try:

        result = subprocess.check_output(

            command_found,
            shell=True,
            text=True,
            encoding="utf-8",
            errors="ignore"

        )

        return result[:4000]

    except Exception as e:

        return f"Erro: {e}"
