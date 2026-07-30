import subprocess


# =========================
# 🧠 QWEN LOCAL
# =========================
def call_qwen(prompt):

    try:

        result = subprocess.run(
            ["ollama", "run", "qwen2.5:7b", prompt],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore"
        )

        return result.stdout.strip()

    except Exception as e:

        return f"Erro Qwen: {e}"
