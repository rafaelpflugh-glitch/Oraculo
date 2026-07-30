from core.provider_stats import get_provider_info
from core.providers import HERMES, QWEN


# =========================
# AUTO ROUTER
# =========================
def route_master(user_input: str):

    text = user_input.lower()

    hermes = get_provider_info(

        HERMES

    )

    qwen = get_provider_info(

        QWEN

    )

    # =========================
    # ARQUITETURA / PROJETO
    # =========================
    if any(

        word in text

        for word in [

            "arquitetura",

            "projeto",

            "design",

            "estrutura",

            "scheduler",

            "oráculo"

        ]

    ):

        if hermes["errors"] > 5:

            return QWEN

        return HERMES

    # =========================
    # EXPLICAÇÕES
    # =========================
    if any(

        word in text

        for word in [

            "explique",

            "o que é",

            "como funciona",

            "por que"

        ]

    ):

        return QWEN

    # =========================
    # ESCOLHA AUTOMÁTICA
    # =========================
    if qwen["average_time"] <= hermes["average_time"]:

        return QWEN

    return HERMES
