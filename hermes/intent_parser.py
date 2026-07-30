def parse_intent(user_message):

    text = user_message.lower().strip()

    # =========================
    # TERMINAL COMMANDS
    # =========================
    terminal_aliases = [

        "cmd",
        "terminal",
        "execute",
        "executa",
        "roda",
        "rodar"

    ]

    for alias in terminal_aliases:

        if text.startswith(alias):

            command = text.replace(alias, "", 1).strip()

            return {

                "type": "terminal",
                "command": command

            }

    # =========================
    # RAW WINDOWS COMMANDS
    # =========================
    raw_commands = [

        "ipconfig",
        "tasklist",
        "systeminfo",
        "ping",
        "netstat"

    ]

    for cmd in raw_commands:

        if text.startswith(cmd):

            return {

                "type": "terminal",
                "command": text

            }

    return {

        "type": "chat",
        "command": None

    }
