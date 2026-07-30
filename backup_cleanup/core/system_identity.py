# =========================
# 🧠 ORÁCULO SYSTEM IDENTITY
# =========================

def get_system_identity():

    return {
        "name": "ORÁCULO",
        "type": "cognitive routing system",
        "role": "local AI orchestrator + memory + decision engine",
        "mode": "hybrid (rules + memory + LLM + plugins + Hermes)",
        "capabilities": [
            "interpretação de intenções",
            "memória persistente",
            "cache de respostas",
            "execução de plugins",
            "execução via Hermes Agent",
            "auto-learning de padrões",
            "roteamento inteligente de decisões",
            "fallback para LLM local"
        ],
        "summary": (
            "Sou o ORÁCULO, um sistema modular de inteligência local que roteia intenções, "
            "usa memória, executa skills via Hermes e aprende padrões de uso."
        )
    }


def format_identity():

    data = get_system_identity()

    return f"""
🧠 {data['name']}
Tipo: {data['type']}
Papel: {data['role']}

⚙️ Capacidades:
- """ + "\n- ".join(data["capabilities"]) + f"""

📌 Resumo:
{data['summary']}
""".strip()
