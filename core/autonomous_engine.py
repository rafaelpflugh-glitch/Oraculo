from core.skill_creator import create_skill_from_text
from core.skill_runtime import load_skill, reload_all_skills
from core.memory_evolution import register_experience

from core.model_executor import execute_model


# =========================
# AUTONOMOUS LOOP CONTROL
# =========================
def analyze_self_improvement(question, answer, decision):

    text = question.lower()

    # =========================
    # DETECTA OPORTUNIDADE DE SKILL
    # =========================
    if any(k in text for k in ["melhorar sistema", "otimizar", "criar ferramenta", "automatizar"]):

        return {
            "action": "suggest_skill",
            "confidence": 0.7
        }

    # =========================
    # PADRÃO
    # =========================
    return {
        "action": "none",
        "confidence": 0.0
    }


# =========================
# LOOP DE EVOLUÇÃO SEGURA
# =========================
def autonomous_cycle(question, answer, decision):

    signal = analyze_self_improvement(question, answer, decision)

    # =========================
    # GERAR SKILL (CONTROLADO)
    # =========================
    if signal["action"] == "suggest_skill":

        prompt = f"""
Crie uma skill útil baseada nesta necessidade:

PERGUNTA:
{question}

RESPOSTA ATUAL:
{answer}

REGRAS:
- apenas código Python
- função run()
- sem acesso perigoso ao sistema
- modular e simples
"""

        code = execute_model(decision["provider"], prompt)

        skill = create_skill_from_text(
            description=prompt,
            provider=decision["provider"]
        )

        # recarrega skills automaticamente
        reload_all_skills()

        return {
            "status": "skill_created",
            "result": skill
        }

    return {
        "status": "no_change"
    }
