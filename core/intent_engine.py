# -*- coding: utf-8 -*-

INTENTS = {
    "memory_query_projects": ["projeto", "projetos", "lista"],
    "memory_query_preferences": ["preferencias", "gostos"],
    "memory_summary": ["o que voce sabe", "quem sou eu"],
    "agent_identity": ["quem e voce", "quem eh voce"],
    "system_status": ["status do sistema"],
    "hermes": ["arquivo", "linux", "wsl", "processo"],
    "continue_project": ["continuar", "retomar", "prosseguir"]
}

def calculate_score(text, keywords):
    score = 0
    text = text.lower()

    for kw in keywords:
        if kw in text:
            score += 1

    return score


def classify_intent(input_data=None, context=None):

    text = ""

    if isinstance(input_data, str):
        text = input_data
    else:
        text = str(input_data or "")

    if context:
        text += " " + str(context)

    text = text.lower()

    best = None
    best_score = 0

    for intent, keywords in INTENTS.items():

        score = calculate_score(text, keywords)

        if score > best_score:
            best_score = score
            best = intent

    if not best:
        return {"intent": "unknown", "score": 0}

    return {
        "intent": best,
        "score": best_score
    }
