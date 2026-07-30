import traceback
from core.skill_registry import get_skill_registry


def run_skill(name: str, payload: str):

    try:

        registry = get_skill_registry()

        module = registry.get(name)

        if not module:

            return f"[SKILL ERROR] {name} não encontrado."

        if hasattr(module, "run"):

            return module.run(payload)

        return f"[SKILL ERROR] {name} não possui run()"

    except Exception as e:

        return f"[SKILL CRASH] {str(e)}\n{traceback.format_exc()}"
