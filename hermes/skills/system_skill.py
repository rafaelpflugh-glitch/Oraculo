import platform
import psutil


# =========================
# 💻 SYSTEM SKILL
# =========================
def run_system_skill(text):

    # CPU
    if "cpu" in text:

        cpu = psutil.cpu_percent(interval=1)

        return f"Uso da CPU: {cpu}%"

    # memória
    if "memoria" in text:

        ram = psutil.virtual_memory()

        return f"Uso de memória: {ram.percent}%"

    # sistema
    if "sistema" in text or "pc" in text:

        return (
            f"Sistema: {platform.system()} "
            f"{platform.release()}"
        )

    return "Skill de sistema executada."
