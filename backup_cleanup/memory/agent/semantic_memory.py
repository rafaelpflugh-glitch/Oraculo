# =========================
# SEMANTIC MEMORY V1
# =========================

SEMANTIC_MAP = {

    # ---------------------
    # ORACULO
    # ---------------------
    "oraculo": [

        "assistente principal",
        "cerebro",
        "cérebro",
        "ia principal",
        "memoria",
        "memória",
        "agente principal"

    ],

    # ---------------------
    # HERMES
    # ---------------------
    "hermes": [

        "executor",
        "agente",
        "execucao",
        "execução",
        "skills",
        "ferramentas"

    ],

    # ---------------------
    # ESP32
    # ---------------------
    "esp32": [

        "wifi",
        "bluetooth",
        "microcontrolador",
        "iot",
        "sensor"

    ],

    # ---------------------
    # ARDUINO
    # ---------------------
    "arduino": [

        "placa",
        "prototipagem",
        "microcontrolador",
        "automacao",
        "automação"

    ],

    # ---------------------
    # RASPBERRY
    # ---------------------
    "raspberry": [

        "linux embarcado",
        "mini pc",
        "servidor",
        "raspberry pi"

    ],

    # ---------------------
    # HORTA
    # ---------------------
    "horta": [

        "plantas",
        "cultivo",
        "hidroponia",
        "sensor de umidade",
        "esp32"

    ],

    # ---------------------
    # MÚSICA
    # ---------------------
    "musica": [

        "guitarra",
        "pedal",
        "sintetizador",
        "audio",
        "áudio"

    ],

    # ---------------------
    # FOTOGRAFIA
    # ---------------------
    "fotografia": [

        "camera",
        "câmera",
        "canon",
        "sebastiao salgado",
        "sebastião salgado"

    ]

}


# =========================
# FIND RELATED PROJECT
# =========================
def find_related_project(text):

    text = text.lower()

    for project, concepts in SEMANTIC_MAP.items():

        if project in text:

            return project

        for concept in concepts:

            if concept in text:

                return project

    return None
