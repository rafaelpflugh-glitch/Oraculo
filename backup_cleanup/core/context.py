# =========================
# 🧠 CONTEXT ENGINE
# =========================

def build_context(user_message):

    context = {

        "user_message": user_message,
        "complexity": 0.5,
        "history": [],
        "emotion": {},
        "memory": {}

    }

    # complexidade simples
    if len(user_message) > 120:

        context["complexity"] = 0.8

    return context
