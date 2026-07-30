SKILL_REGISTRY = {}


def register_skill(name, func, metadata):

    SKILL_REGISTRY[name] = {
        "func": func,
        "metadata": metadata
    }


def get_skill(name):

    return SKILL_REGISTRY.get(name)


def list_skills():

    return SKILL_REGISTRY


def skill_exists(name):

    return name in SKILL_REGISTRY
