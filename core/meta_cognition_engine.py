from core.model_executor import execute_model


# =========================
# ANALISA O PRÓPRIO SISTEMA
# =========================
def analyze_system(question, decision, answer):

    text = question.lower()

    triggers = [
        "melhorar sistema",
        "otimizar oráculo",
        "como poderia ser melhor",
        "refatorar",
        "arquitetura"
    ]

    if any(t in text for t in triggers):

        return {
            "action": "suggest_improvement",
            "confidence": 0.7
        }

    return {
        "action": "none",
        "confidence": 0.0
    }


# =========================
# GERADOR DE SUGESTÃO META
# =========================
def generate_meta_suggestion(provider, question, context):

    prompt = f"""
Você é o ORÁCULO analisando a si mesmo.

Seu objetivo é sugerir melhorias no sistema.

CONTEXTO:
{context}

PERGUNTA DO USUÁRIO:
{question}

REGRAS:
- NÃO altere código diretamente
- apenas sugira melhorias
- foque em arquitetura, performance e clareza
- mantenha segurança como prioridade
- seja técnico e objetivo

Responda com sugestões estruturadas.
"""

    return execute_model(provider, prompt)
