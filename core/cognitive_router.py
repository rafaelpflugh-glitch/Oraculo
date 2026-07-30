from core.skill_registry import build_skill_registry
from integrations.hermes_adapter import execute as hermes_execute


# =========================
# ROUTER COGNITIVO
# =========================
def route(user_message: str):

    skills = build_skill_registry()

    # =========================
    # 1. TENTA SKILL LOCAL
    # =========================
    for name, module in skills.items():

        if hasattr(module, "execute"):

            try:

                if module.execute.__code__.co_argcount >= 1:

                    result = module.execute(user_message)

                    if result is not None:

                        return result

            except Exception:

                continue

    # =========================
    # 2. FALLBACK HERMES
    # =========================
    return hermes_execute(user_message)
