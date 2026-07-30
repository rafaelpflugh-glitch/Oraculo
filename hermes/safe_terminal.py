import subprocess


# =========================
# 🛡️ COMANDOS PERMITIDOS
# =========================
ALLOWED = [

    "ipconfig",
    "tasklist",
    "systeminfo",
    "ping",
    "netstat",
    "whoami",
    "hostname"

]


# =========================
# ❌ COMANDOS BLOQUEADOS
# =========================
BLOCKED = [

    "format",
    "del",
    "shutdown",
    "rd ",
    "rmdir",
    "diskpart",
    "powershell",
    "reg delete",
    "taskkill",
    "sc delete"

]


# =========================
# 🛡️ TERMINAL SAFE EXECUTOR
# =========================
def execute_safe_terminal(command):

    cmd = command.lower().strip()

    # =========================
    # BLACKLIST
    # =========================
    for blocked in BLOCKED:

        if blocked in cmd:

            return "⛔ Comando bloqueado por segurança."

    # =========================
    # WHITELIST
    # =========================
    allowed = False

    for safe in ALLOWED:

        if cmd.startswith(safe):

            allowed = True
            break

    if not allowed:

        return "⚠️ Comando não permitido."

    # =========================
    # EXECUÇÃO
    # =========================
    try:

        result = subprocess.check_output(

            command,
            shell=True,
            timeout=8,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="ignore"

        )

        # limita output gigante
        return result[:4000]

    except subprocess.TimeoutExpired:

        return "⏰ Comando demorou demais."

    except Exception as e:

        return f"Erro: {e}"
