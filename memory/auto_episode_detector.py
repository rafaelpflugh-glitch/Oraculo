
from memory.episodic_memory import add_episode


# =========================
# PALAVRAS IMPORTANTES
# =========================
IMPORTANT_WORDS = [

    "ideia",

    "projeto",

    "sonho",

    "objetivo",

    "arquitetura",

    "magus",

    "oráculo",

    "consciência",

    "memória",

    "personalidade",

    "alma",

    "futuro",

    "importante"

]


# =========================
# DETECTOR DE EPISÓDIOS
# =========================
def detect_episode(

        question: str,

        answer: str):

    text = (

        question +

        " " +

        answer

    ).lower()

    score = 0

    for word in IMPORTANT_WORDS:

        if word in text:

            score += 1

    if score >= 2:

        add_episode(

            text=question,

            category="conversation",

            importance=min(

                score,

                10

            )

        )

        return True

    return False

