# memory/agent/intent_engine.py

INTENTS = {
    "memory_query": {
        "keywords": ["projetos", "memoria", "lembrar", "preferencias", "o que voce sabe"],
        "score": 0
    },

    "agent_info": {
        "keywords": ["quem é você", "arquitetura", "modelo", "oraculo"],
        "score": 0
    },

    "terminal": {
        "keywords": ["cmd", "terminal", "bash", "executar", "echo", "python script"],
        "score": 0
    },

    "network": {
        "keywords": ["ip", "wifi", "ping", "rede", "host"],
        "score": 0
    },

    "hermes": {
        "keywords": ["arquivo", "linux", "wsl", "processo"],
        "score": 0
    }
}


def classify_intent(text: str):

    text = text.lower()

    best_intent = None
    best_score = 0

    for intent, data in INTENTS.items():

        score = 0

        for kw in data["keywords"]:

            if kw in text:
                score += 1

        if score > best_score:
            best_score = score
            best_intent = intent

    return best_intent, best_score
