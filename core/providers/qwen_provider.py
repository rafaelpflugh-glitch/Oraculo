import requests


# =========================
# QWEN PROVIDER
# =========================
def run(prompt: str):

    try:

        response = requests.post(

            "http://localhost:11434/api/generate",

            json={
                "model": "qwen2.5:7b",
                "prompt": prompt,
                "stream": False
            },

            timeout=120

        )

        response.raise_for_status()

        data = response.json()

        return data.get(
            "response",
            "[QWEN ERROR] resposta vazia"
        )

    except requests.exceptions.Timeout:

        return "[QWEN ERROR] timeout"

    except requests.exceptions.ConnectionError:

        return "[QWEN ERROR] Ollama offline"

    except Exception as e:

        return f"[QWEN ERROR] {str(e)}"
