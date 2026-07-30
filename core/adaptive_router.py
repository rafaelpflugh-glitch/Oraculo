from core.skill_registry import build_skill_registry
from core.feedback_engine import get_skill_score


# =========================
# ROUTER ADAPTATIVO
# =========================
def route_skill(user_message: str, registry=None):

    if registry is None:
        registry = build_skill_registry()

    best_skill = None
    best_score = -1

    # =========================
    # AVALIA TODAS AS SKILLS
    # =========================
    for name, module in registry.items():

        try:
            # pega score real baseado em histórico
            score = get_skill_score(name)

            # fallback se skill não tiver meta
            if hasattr(module, "skill_definition"):
                meta = module.skill_definition()
            else:
                meta = {}

            tags = meta.get("tags", [])

            # bônus simples por match de intenção
            bonus = sum(
                0.1 for tag in tags
                if tag in user_message.lower()
            )

            final_score = score + bonus

            if final_score > best_score:
                best_score = final_score
                best_skill = name

        except Exception:
            continue

    return best_skill
