from core.skill_loader import load_skills

_REGISTRY = {}


def build_skill_registry():

    global _REGISTRY

    _REGISTRY = load_skills()

    return _REGISTRY


def get_skill_registry():

    return _REGISTRY
