import requests
import json


# =========================
# STREAM EXECUTOR
# RESPOSTA VIVA DO OLLAMA
# =========================
def stream_model(
    provider: str,
    prompt: str
):

    url = "http://localhost:11434/api/generate"

    payload = {

        "model": provider,

        "prompt": prompt,

        "stream": True

    }

    full_text = ""

    try:

        response = requests.post(

            url,

            json=payload,

            stream=True,

            timeout=300

        )

        response.raise_for_status()

        for line in response.iter_lines():

            if not line:
                continue

            try:

                data = json.loads(

                    line.decode(

                        "utf-8"

                    )

                )

            except Exception:

                continue

            token = data.get(

                "response",

                ""

            )

            # =========================
            # RESPOSTA VIVA
            # =========================
            print(

                token,

                end="",

                flush=True

            )

            full_text += token

        print()

        return full_text

    except requests.exceptions.ConnectionError:

        return (
            "[STREAM ERROR] "
            "Ollama não está rodando em localhost:11434"
        )

    except Exception as e:

        return (

            f"[STREAM ERROR] {str(e)}"

        )
