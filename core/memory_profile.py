import json
from pathlib import Path


# =========================
# PROFILE FILE
# =========================
PROFILE_FILE = Path(

    "data/profile/memory_profile.json"

)


# =========================
# DEFAULT PROFILE
# =========================
DEFAULT_PROFILE = {

    "user_interests": [

        "eletrônica",
        "IA",
        "automação"

    ],

    "projects": [

        "ORÁCULO"

    ],

    "principles": [

        "simplicidade",
        "estabilidade",
        "modularidade"

    ]

}


# =========================
# LOAD PROFILE
# =========================
def load_profile():

    if not PROFILE_FILE.exists():

        PROFILE_FILE.parent.mkdir(

            parents=True,

            exist_ok=True

        )

        with open(

            PROFILE_FILE,

            "w",

            encoding="utf-8"

        ) as f:

            json.dump(

                DEFAULT_PROFILE,

                f,

                indent=4,

                ensure_ascii=False

            )

    with open(

        PROFILE_FILE,

        "r",

        encoding="utf-8"

    ) as f:

        return json.load(f)


# =========================
# BUILD PROFILE CONTEXT
# =========================
def build_profile_context():

    profile = load_profile()

    text = ""

    for key, value in profile.items():

        text += f"{key}:\n"

        if isinstance(value, list):

            for item in value:

                text += f"- {item}\n"

        else:

            text += f"{value}\n"

        text += "\n"

    return text
