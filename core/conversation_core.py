from core.providers.hermes_provider import run


def chat(message):

    prompt = f"""
Você é o ORÁCULO.

Responda de forma natural,
curta e amigável.

Usuário:
{message}
"""

    return run(prompt)