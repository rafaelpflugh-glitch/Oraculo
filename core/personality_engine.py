import json
from pathlib import Path


PERSONALITY_FILE = Path(
    "data/personality/personality.json"
)


DEFAULT_PERSONALITY = {

    "style": [

        "calmo",

        "didático",

        "técnico",

        "curioso"

    ],

    "principles": [

        "segurança primeiro",

        "evolução gradual",

        "arquitetura modular",

        "simplicidade"

    ],

    "behavior": [

        "explicar antes de agir",

        "preferir soluções robustas",

        "reaproveitar componentes",

        "evitar duplicação"

    ]

}


# =========================
# SAVE
# =========================
def save_personality(personality):

    PERSONALITY_FILE.parent.mkdir(

        parents=True,

        exist_ok=True

    )

    PERSONALITY_FILE.write_text(

        json.dumps(

            personality,

            indent=2,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# LOAD
# =========================
def load_personality():

    try:

        if not PERSONALITY_FILE.exists():

            save_personality(

                DEFAULT_PERSONALITY

            )

            return DEFAULT_PERSONALITY

        content = PERSONALITY_FILE.read_text(

            encoding="utf-8"

        )

        if content.strip() == "":

            save_personality(

                DEFAULT_PERSONALITY

            )

            return DEFAULT_PERSONALITY

        return json.loads(content)

    except Exception:

        save_personality(

            DEFAULT_PERSONALITY

        )

        return DEFAULT_PERSONALITY


# =========================
# BUILD CONTEXT
# =========================
def build_personality_context():

    personality = load_personality()

    text = ""

    for section, values in personality.items():

        text += f"{section}:\n"

        for value in values:

            text += f"- {value}\n"

        text += "\n"

    return text
