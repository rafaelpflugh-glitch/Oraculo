import json
from pathlib import Path

from core.skill_registry import get_skill_registry


CAPABILITY_FILE = Path(
    "data/capabilities/capabilities.json"
)


DEFAULT_CAPABILITIES = {

    "reasoning": [

        "responder perguntas",

        "explicar conceitos",

        "planejar objetivos",

        "criar subtarefas",

        "registrar memória",

        "explicar decisões"

    ],

    "system": [

        "usar modelos locais",

        "executar skills",

        "controlar serviços",

        "operar via shell"

    ],

    "memory": [

        "memória recente",

        "resumo de conversas",

        "perfil persistente",

        "identidade"

    ]

}


# =========================
# SAVE
# =========================
def save_capabilities(capabilities):

    CAPABILITY_FILE.parent.mkdir(

        parents=True,

        exist_ok=True

    )

    CAPABILITY_FILE.write_text(

        json.dumps(

            capabilities,

            indent=2,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# LOAD
# =========================
def load_capabilities():

    if not CAPABILITY_FILE.exists():

        save_capabilities(

            DEFAULT_CAPABILITIES

        )

        return DEFAULT_CAPABILITIES

    try:

        content = CAPABILITY_FILE.read_text(

            encoding="utf-8"

        )

        if content.strip() == "":

            save_capabilities(

                DEFAULT_CAPABILITIES

            )

            return DEFAULT_CAPABILITIES

        return json.loads(content)

    except Exception:

        save_capabilities(

            DEFAULT_CAPABILITIES

        )

        return DEFAULT_CAPABILITIES


# =========================
# BUILD CONTEXT
# =========================
def build_capability_context():

    capabilities = load_capabilities()

    skills = get_skill_registry()

    text = ""

    text += "CAPACIDADES DO ORÁCULO\n\n"

    for section, values in capabilities.items():

        text += f"{section.upper()}\n"

        for item in values:

            text += f"- {item}\n"

        text += "\n"

    text += "SKILLS CARREGADAS\n"

    for skill in skills.keys():

        text += f"- {skill}\n"

    text += "\n"

    return text
