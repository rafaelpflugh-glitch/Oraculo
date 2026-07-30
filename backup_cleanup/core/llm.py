import subprocess
from core.context_engine import build_memory_context


# =========================
# LLM CALL (CLEAN)
# =========================
def call_llm(user_message):

    try:

        memory_context = build_memory_context()

        prompt = f"""
Você é o ORÁCULO.

Você possui memória persistente.

Use a memória quando relevante.

MEMÓRIA:
{memory_context}

USUÁRIO:
{user_message}

ORÁCULO:
"""

        result = subprocess.check_output(

            [
                "ollama",
                "run",
                "qwen2.5:7b"
            ],

            input=prompt,
            text=True,
            encoding="utf-8",
            errors="ignore"

        )

        return result.strip()

    except Exception as e:

        return f"Erro LLM: {e}"
