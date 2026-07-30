import os
from pathlib import Path
import json


# =========================
# SKILL OUTPUT DIR
# =========================
SKILL_DIR = Path(

    "skills"

)

SKILL_DIR.mkdir(

    exist_ok=True

)


# =========================
# BUILD SKILL FILE
# =========================
def build_skill_file(skill_data: dict):

    name = skill_data["name"]

    file_path = SKILL_DIR / f"{name}.py"


    code = f"""

# =========================
# AUTO GENERATED SKILL
# {name}
# =========================


def run(context=None):

    \"\"\"

    Skill: {skill_data['description']}

    \"\"\"

    return {{

        "status": "ok",

        "skill": "{name}",

        "input": context

    }}


"""


    file_path.write_text(

        code.strip(),

        encoding="utf-8"

    )

    return str(file_path)


# =========================
# REGISTER SKILL
# =========================
def register_skill(skill_data: dict):

    try:

        path = build_skill_file(

            skill_data

        )

        return {

            "status": "created",

            "file": path,

            "skill": skill_data["name"]

        }

    except Exception as e:

        return {

            "status": "error",

            "error": str(e)

        }


# =========================
# BUILD FROM PROPOSAL
# =========================
def build_from_proposal(proposal: dict):

    return register_skill(

        proposal

    )
