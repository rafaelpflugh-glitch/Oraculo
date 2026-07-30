import time
import requests

from core.provider_stats import register_provider_call


# =========================
# MAPEAMENTO DOS MODELOS
# =========================
MODEL_MAP = {

    "qwen": "qwen3:8b",

    "hermes": "hermes3:latest"

}


# =========================
# MODEL EXECUTOR
# =========================
def execute_model(provider: str, prompt: str):

    start = time.time()

    success = True

    model_name = MODEL_MAP.get(

        provider,

        "qwen3:8b"

    )

    try:

        response = requests.post(

            "http://localhost:11434/api/generate",

            json={

                "model": model_name,

                "prompt": prompt,

                "stream": False

            },

            timeout=120

        )

        response.raise_for_status()

        data = response.json()

        result = data.get(

            "response",

            ""

        )

    except Exception as e:

        success = False

        result = (

            f"[MODEL ERROR {provider}] {e}"

        )

    elapsed = time.time() - start

    try:

        register_provider_call(

            provider=provider,

            elapsed_time=elapsed,

            success=success

        )

    except Exception:

        pass

    return result
