from core.identity_versioning import (
    get_current_identity
)

from core.personality_evolution import (
    get_current_personality
)

from memory.episodic_search_engine import (
    load_episodes
)

from core.reflection_engine import (
    load_reflections
)


# =========================
# BUILD NARRATIVE
# =========================
def build_narrative():

    identity = get_current_identity()

    personality = get_current_personality()

    reflections = load_reflections()

    episodes = load_episodes()

    text = []

    text.append("ORÁCULO")
    text.append("")

    text.append(
        f"Versão: {identity.get('version',1)}"
    )

    text.append("")

    text.append(
        "Personalidade:"
    )

    text.append(
        str(
            personality.get(
                "style",
                "analítico"
            )
        )
    )

    text.append("")

    text.append(
        "Reflexões recentes:"
    )

    for item in reflections[-5:]:

        text.append(

            "- " +

            item.get(

                "summary",

                ""

            )

        )

    text.append("")

    text.append(
        "Eventos recentes:"
    )

    for item in episodes[-5:]:

        text.append(

            "- " +

            item.get(

                "text",

                ""

            )

        )

    text.append("")
    text.append(
        "Sistema em evolução."
    )

    return "\n".join(text)
