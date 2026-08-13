# core/llm.py

from typing import Optional

from core.model_executor import execute_model


# =====================================================
# ORÁCULO
# LLM FACADE
#
# Ponto único de entrada para geração de texto.
# Mantém compatibilidade com o router atual.
# =====================================================


class LLM:

    def __init__(self):

        self.history = []

    # =================================================
    # GENERATE RESPONSE
    # =================================================

    def generate(
        self,
        prompt: str,
        context: Optional[str] = None,
        provider: str = "hermes3:latest"
    ):

        if context:

            full_prompt = (
                f"{context}\n\n"
                f"{prompt}"
            )

        else:

            full_prompt = prompt

        response = execute_model(
            provider=provider,
            prompt=full_prompt
        )

        self.history.append(
            {
                "prompt": prompt,
                "context": context,
                "provider": provider,
                "response": response
            }
        )

        return response

    # =================================================
    # REPORT
    # =================================================

    def report(self):

        return {
            "total_calls": len(self.history)
        }


# =====================================================
# SINGLETON
# =====================================================

llm = LLM()


# =====================================================
# COMPATIBILITY FUNCTION
# =====================================================

def call_llm(
    prompt: str,
    context: Optional[str] = None,
    provider: str = "hermes3:latest"
):
    """
    API compatível utilizada pelo core.router.

    Mantém o router desacoplado da implementação concreta
    do executor/modelo.
    """

    return llm.generate(
        prompt=prompt,
        context=context,
        provider=provider
    )