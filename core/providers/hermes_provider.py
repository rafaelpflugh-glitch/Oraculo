import requests

from core.providers import HERMES


# =========================
# HERMES PROVIDER
# =========================
def run(prompt: str):

    try:

        response = requests.post(

            "http://localhost:11434/api/generate",

            json={

                "model": HERMES,

                "prompt": prompt,

                "stream": False

            },

            timeout=180

        )

        response.raise_for_status()

        data = response.json()

        return data.get(

            "response",

            "[HERMES ERROR] resposta vazia"

        )

    except requests.exceptions.Timeout:

        return "[HERMES ERROR] timeout"

    except requests.exceptions.ConnectionError:

        return "[HERMES ERROR] Ollama offline"

    except Exception as e:

        return f"[HERMES ERROR] {str(e)}"
