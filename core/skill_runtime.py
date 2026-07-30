import importlib
import sys
from pathlib import Path

SKILL_DIR = Path("skills")

# =========================
# REGISTRY EM MEMÓRIA
# =========================
LOADED_SKILLS = {}


# =========================
# CARREGAR SKILL
# =========================
def load_skill(module_name: str):

    try:

        if module_name in sys.modules:

            importlib.reload(sys.modules[module_name])

        module = importlib.import_module(f"skills.{module_name}")

        LOADED_SKILLS[module_name] = module

        return {

            "status": "loaded",

            "skill": module_name

        }

    except Exception as e:

        return {

            "status": "error",

            "reason": str(e)

        }


# =========================
# RECARREGAR TODAS
# =========================
def reload_all_skills():

    results = []

    for file in SKILL_DIR.glob("*.py"):

        name = file.stem

        results.append(load_skill(name))

    return results


# =========================
# EXECUTAR SKILL
# =========================
def run_skill(name: str, *args, **kwargs):

    skill = LOADED_SKILLS.get(name)

    if not skill:

        return {

            "status": "not_loaded",

            "skill": name

        }

    if hasattr(skill, "run"):

        return skill.run(*args, **kwargs)

    return {

        "status": "invalid_skill",

        "reason": "missing run()"

    }
