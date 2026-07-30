from memory.agent.short_term import save_short_term
from memory.agent.long_term import save_long_term
from memory.agent.project_memory import save_project
from memory.agent.preference_memory import save_preference
from memory.agent.semantic_memory import find_related_project


# =========================
# MEMORY ROUTER
# =========================
def process_memory(user_message, response):

    text = user_message.lower().strip()

    # =========================
    # SHORT TERM (SEMPRE)
    # =========================
    save_short_term(user_message, response)

    # =========================
    # SEMANTIC PROJECT DETECTION
    # =========================
    detected_project = find_related_project(text)

    if detected_project:

        save_project(
            detected_project,
            {
                "user": user_message,
                "assistant": response
            }
        )

    else:

        # =========================
        # FALLBACK KEYWORDS
        # =========================
        project_map = {

            "oraculo": "oraculo",
            "hermes": "hermes",
            "esp32": "esp32",
            "arduino": "arduino",
            "raspberry": "raspberry",
            "horta": "horta",
            "fotografia": "fotografia",
            "musica": "musica",
            "automacao": "automacao",
            "automação": "automacao",
            "eletronica": "eletronica",
            "eletrônica": "eletronica"

        }

        for keyword, project_name in project_map.items():

            if keyword in text:

                save_project(
                    project_name,
                    {
                        "user": user_message,
                        "assistant": response
                    }
                )

    # =========================
    # PREFERENCES
    # =========================
    if any(
        x in text for x in [
            "prefiro",
            "gosto",
            "sempre",
            "quero"
        ]
    ):

        save_preference(user_message, response)

    # =========================
    # LEGACY LONG TERM
    # =========================
    if any(
        x in text for x in [
            "python",
            "cmd",
            "script",
            "automatizar"
        ]
    ):

        save_long_term(
            category="automation",
            content=user_message
        )
