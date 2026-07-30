import requests
import json


# =========================
# STREAMING EXECUTOR OLLAMA
# =========================
def execute_model_stream(provider: str, prompt: str):

    try:

        response = requests.post(

            "http://localhost:11434/api/generate",

            json={
                "model": provider,
                "prompt": prompt,
                "stream": True
            },

            stream=True,
            timeout=300

        )

        response.raise_for_status()

        full_text = ""

        for line in response.iter_lines():

            if not line:

                continue

            data = json.loads(line.decode("utf-8"))

            token = data.get("response", "")

            full_text += token

            # 🔥 STREAM OUTPUT (IMEDIATO)
            print(token, end="", flush=True)

            if data.get("done"):

                break

        print()  # newline final

        return full_text

    except Exception as e:

        return f"[STREAM ERROR] {e}"
