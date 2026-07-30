from core.skill_governor import create_skill
from core.model_executor import execute_model


# =========================
# PROMPT DE GERAÇÃO DE SKILL
# =========================
def build_skill_prompt(description: str):

    return f"""
Você é um gerador de skills para o sistema ORÁCULO.

Crie uma skill Python simples e segura.

REGRAS OBRIGATÓRIAS:
- deve conter função run()
- NÃO usar os.system
- NÃO usar subprocess
- NÃO usar exec ou eval
- deve ser simples e modular
- deve retornar um resultado claro

DESCRIÇÃO DA SKILL:
{description}

RETORNE APENAS O CÓDIGO PYTHON COMPLETO.
"""


# =========================
# GERAR SKILL
# =========================
def generate_skill(provider: str, description: str):

    prompt = build_skill_prompt(description)

    code = execute_model(provider, prompt)

    return code


# =========================
# PIPELINE COMPLETO
# =========================
def create_skill_from_text(description: str, provider: str):

    code = generate_skill(provider, description)

    # nome automático simples
    name = "auto_skill"

    result = create_skill(name, code)

    return result
