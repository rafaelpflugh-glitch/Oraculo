# =========================
# INTENT PARSER
# ORÁCULO UX SHELL
# =========================

def parse_intent(text: str):

    t = text.lower()

    # =========================
    # CREATE SKILL
    # =========================
    if "skill" in t and (
        "cria" in t
        or "criar" in t
        or "faça" in t
        or "faca" in t
    ):

        return {

            "action": "create_skill"

        }

    # =========================
    # STATUS
    # =========================
    if (

        "status" in t
        or "como está" in t
        or "como esta" in t
        or "estado do sistema" in t

    ):

        return {

            "action": "status"

        }

    # =========================
    # MEMORY
    # =========================
    if (

        "memória" in t
        or "memoria" in t

    ):

        return {

            "action": "memory"

        }

    # =========================
    # EXECUTE
    # =========================
    if (

        "executa" in t
        or "roda" in t

    ):

        return {

            "action": "execute"

        }

    # =========================
    # THINK NORMAL
    # =========================
    return {

        "action": "think"

    }
