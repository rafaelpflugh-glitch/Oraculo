import subprocess


# =========================
# 🌐 NETWORK SKILL
# =========================
def execute_network_skill(user_message):

    text = user_message.lower().strip()

    # ping automático
    if text.startswith("ping "):

        try:

            result = subprocess.check_output(
                text,
                shell=True,
                text=True,
                encoding="utf-8",
                errors="ignore"
            )

            return result

        except Exception as e:

            return f"Erro no ping: {e}"

    return None
