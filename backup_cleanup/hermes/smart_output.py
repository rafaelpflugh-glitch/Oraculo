def smart_summarize(command, output):

    text = output.lower()

    # =========================
    # TASKLIST
    # =========================
    if "tasklist" in command:

        lines = output.splitlines()

        important = []

        for line in lines:

            lower = line.lower()

            if any(x in lower for x in [

                "chrome.exe",
                "code.exe",
                "steam",
                "ollama",
                "python.exe"

            ]):

                important.append(line.strip())

        summary = "Processos importantes encontrados:\n\n"

        if important:

            summary += "\n".join(important[:15])

        else:

            summary += "Nenhum processo importante encontrado."

        return summary

    # =========================
    # IPCONFIG
    # =========================
    if "ipconfig" in command:

        lines = output.splitlines()

        ips = []

        for line in lines:

            if "ipv4" in line.lower():

                ips.append(line.strip())

        if ips:

            return "IPs encontrados:\n\n" + "\n".join(ips)

        return output

    # =========================
    # SYSTEMINFO
    # =========================
    if "systeminfo" in command:

        important = []

        keywords = [

            "nome do sistema operacional",
            "memória física total",
            "processador",
            "modelo do sistema",
            "versão do bios"

        ]

        for line in output.splitlines():

            lower = line.lower()

            if any(k in lower for k in keywords):

                important.append(line.strip())

        return "\n".join(important)

    return output
