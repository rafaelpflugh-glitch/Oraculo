# =========================
# EXECUTOR DE INTENÇÕES
# =========================

def execute_intents(ranking, handlers):

    responses = []

    for intent_name, score in ranking:

        if score <= 0:
            continue

        if intent_name not in handlers:
            continue

        try:

            result = handlers[intent_name]()

            if result:

                responses.append(
                    f"[{intent_name}]\n{result}"
                )

        except Exception as e:

            responses.append(
                f"[ERRO {intent_name}] {e}"
            )

    return "\n\n".join(responses)
