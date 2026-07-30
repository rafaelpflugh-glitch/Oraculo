import json
from pathlib import Path


SKILL_DIR = Path("skills")


# =========================
# REGRAS DE SEGURANÇA
# =========================
BLOCKED_PATTERNS = [

    "os.system",
    "subprocess",
    "eval",
    "exec",
    "__import__",

]


# =========================
# VALIDAR SKILL
# =========================
def validate_skill(code: str) -> dict:

    lower = code.lower()

    for pattern in BLOCKED_PATTERNS:

        if pattern in lower:

            return {

                "approved": False,

                "reason": f"blocked pattern detected: {pattern}"

            }

    if "def run" not in lower:

        return {

            "approved": False,

            "reason": "missing required entrypoint: run()"

        }

    return {

        "approved": True,

        "reason": "safe skill"

    }


# =========================
# SALVAR SKILL
# =========================
def save_skill(name: str, code: str):

    path = SKILL_DIR / f"{name}.py"

    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(code, encoding="utf-8")


# =========================
# CREATE SKILL (SAFE PIPELINE)
# =========================
def create_skill(name: str, code: str):

    result = validate_skill(code)

    if not result["approved"]:

        return {

            "status": "rejected",

            "reason": result["reason"]

        }

    save_skill(name, code)

    return {

        "status": "created",

        "skill": name

    }
