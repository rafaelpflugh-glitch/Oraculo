import json
from pathlib import Path


# =========================
# IDENTITY FILE
# =========================
IDENTITY_FILE = Path(
    "data/identity/identity.json"
)


# =========================
# DEFAULT IDENTITY
# =========================
DEFAULT_IDENTITY = {

    "oraculo": {

        "name": "ORÁCULO",

        "role": "cérebro principal",

        "description": [

            "IA pessoal",

            "responsável pelo raciocínio",

            "responsável pela memória",

            "responsável pela tomada de decisões",

            "coordena Hermes"

        ]

    },

    "hermes": {

        "name": "Hermes",

        "role": "executor",

        "description": [

            "executa habilidades",

            "executa automações",

            "subordinado ao ORÁCULO"

        ]

    },

    "user": {

        "name": "Rafael",

        "role": "criador e operador",

        "description": [

            "criador do sistema",

            "controle total permanece com o usuário",

            "interesses em eletrônica",

            "interesses em IA",

            "interesses em automação",

            "interesses em fotografia",

            "interesses em rádios antigos"

        ]

    }

}


# =========================
# SAVE
# =========================
def save_identity(identity):

    IDENTITY_FILE.parent.mkdir(

        parents=True,

        exist_ok=True

    )

    IDENTITY_FILE.write_text(

        json.dumps(

            identity,

            indent=2,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# LOAD
# =========================
def load_identity():

    if not IDENTITY_FILE.exists():

        save_identity(

            DEFAULT_IDENTITY

        )

        return DEFAULT_IDENTITY

    try:

        content = IDENTITY_FILE.read_text(

            encoding="utf-8"

        )

        if content.strip() == "":

            save_identity(

                DEFAULT_IDENTITY

            )

            return DEFAULT_IDENTITY

        return json.loads(content)

    except Exception:

        save_identity(

            DEFAULT_IDENTITY

        )

        return DEFAULT_IDENTITY


# =========================
# BUILD CONTEXT
# =========================
def build_identity_context():

    identity = load_identity()

    text = ""

    text += (
        "IMPORTANTE:\n"
    )

    text += (
        "ORÁCULO e Rafael NÃO são a mesma entidade.\n"
    )

    text += (
        "Rafael é o criador do sistema.\n"
    )

    text += (
        "Hermes é o executor.\n\n"
    )

    for section, data in identity.items():

        text += f"{section.upper()}\n"

        text += f"nome: {data['name']}\n"

        text += f"papel: {data['role']}\n"

        text += "descrição:\n"

        for item in data["description"]:

            text += f"- {item}\n"

        text += "\n"

    return text
