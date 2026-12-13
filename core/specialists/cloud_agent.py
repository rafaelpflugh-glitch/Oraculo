# -*- coding: utf-8 -*-
"""
Agente Especialista: NUVEM / ESCALONAMENTO GRÁTIS (@nuvem) — CAMADA 3
Escala tarefas pesadas de programação, arquitetura ou criação longa para provedores
OpenAI-compatible gratuitos (FreeLLMAPI local em 127.0.0.1:31415, NVIDIA NIM, OpenRouter ou Colab 96GB),
mantendo um filtro Sentry de privacidade contra vazamento de chaves.
"""

from core.specialists.base import SpecialistAgent

AGENT = SpecialistAgent(
    id="nuvem",
    badge="AGENTE NUVEM // CAMADA 3 ESCALONAMENTO",
    description="Escala tarefas pesadas para FreeLLMAPI (127.0.0.1:31415), NVIDIA NIM, OpenRouter ou GPU Colab 96GB sob demanda.",
    model_role="cloud",
    triggers=[
        "@nuvem", "/escalar", "escalar para nuvem", "usar nuvem", "freellmapi",
        "nvidia nim", "openrouter", "colab 96"
    ],
    allowed_tools=[
        "read_file",
        "write_file",
        "run_python_code",
        "sovereign_web_search",
    ],
    instructions=(
        "Você é o Agente de Escalonamento Camada 3 do ORÁCULO. "
        "Resolva tarefas complexas de arquitetura, geração completa de sistemas e refatorações pesadas em português do Brasil, "
        "entregando código pronto, limpo e bem estruturado."
    ),
)
