# =========================
# 🧠 ORÁCULO INTENT ENGINE V2
# MULTI INTENT
# =========================

INTENTS = {

    "memory_query_projects": [
        "projeto",
        "projetos",
        "quais projetos",
        "lista de projetos"
    ],

    "memory_query_preferences": [
        "preferencias",
        "preferências",
        "gostos"
    ],

    "memory_summary": [
        "o que voce sabe",
        "o que você sabe",
        "minha memoria",
        "quem sou eu"
    ],

    "memory_status": [
        "status da memoria",
        "status da memória"
    ],

    "agent_identity": [
        "quem é você",
        "quem eh voce"
    ],

    "system_status": [
        "status do sistema",
        "status do oraculo",
        "status do oráculo"
    ],

    "hermes": [
    "arquivo",
    "linux",
    "wsl",
    "processo"
],

"continue_project": [
    "continuar",
    "continue",
    "prosseguir",
    "retomar"
],

}


# =========================
# SCORE
# =========================
def calculate_score(text, keywords):

    score = 0

    text = text.lower()

    for keyword in keywords:

        keyword = keyword.lower()

        if keyword in text:

            score += 1

            if len(keyword.split()) > 1:
                score += 0.5

    if len(text.split()) > 5:
        score += 0.2

    return score


# =========================
# MULTI INTENT
# =========================
def classify_intent(user_message):

    ranking = []

    for intent_name, keywords in INTENTS.items():

        score = calculate_score(
            user_message,
            keywords
        )

        if score > 0:

            ranking.append(
                (
                    intent_name,
                    score
                )
            )

    ranking.sort(
        key=lambda x: x[1],
        reverse=True
    )

    if not ranking:

        return [
            (
                "unknown",
                0
            )
        ]

    return ranking
