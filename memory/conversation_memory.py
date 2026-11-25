conversation_history = []


# =========================
# ADD MESSAGE
# =========================
def add_message(role, content):

    global conversation_history

    conversation_history.append({

        "role": role,
        "content": content

    })

    # mantém apenas últimas mensagens
    conversation_history = conversation_history[-10:]


# =========================
# GET CONTEXT
# =========================
def get_conversation_context():

    text = ""

    for msg in conversation_history:

        role = msg["role"]
        content = msg["content"]

        text += f"{role}: {content}\n"

    return text



def load_conversation_memory():
    return []
