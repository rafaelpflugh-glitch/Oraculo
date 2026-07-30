import subprocess


def run(payload: str) -> str:

    text = str(payload).strip()

    if text.lower().startswith("echo "):
        return text[5:].strip()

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


def skill_definition():

    return {
        "name": "terminal_skill",
        "tags": ["terminal", "cmd", "windows"],
        "description": "Executa comandos locais"
    }
