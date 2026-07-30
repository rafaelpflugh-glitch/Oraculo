from core.plugin_manager import run_plugin
from integrations.hermes_adapter import run_hermes_skill
from core.llm import call_llm


# =========================
# PRIORITY ENGINE V1
# =========================
def execute_pipeline(user_message, intent, memory_context=None):

    text = user_message.lower()

    # =========================
    # 1. PLUGINS (MAIOR PRIORIDADE)
    # =========================
    plugin_result = run_plugin(user_message)

    if plugin_result:
        return {
            "source": "plugin",
            "result": plugin_result
        }


    # =========================
    # 2. HERMES (EXECUÇÃO LOCAL / SISTEMA)
    # =========================
    if intent == "hermes":

        hermes_response = run_hermes_skill(
            skill_name="auto",
            payload={"input": user_message}
        )

        return {
            "source": "hermes",
            "result": hermes_response
        }


    # =========================
    # 3. MEMORY BOOST (contexto opcional)
    # =========================
    if memory_context:

        enriched_input = f"""
MEMÓRIA:
{memory_context}

USUÁRIO:
{user_message}
"""

    else:
        enriched_input = user_message


    # =========================
    # 4. LLM FALLBACK (último nível)
    # =========================
    response = call_llm(enriched_input)

    return {
        "source": "llm",
        "result": response
    } 
