import json
import os

REGISTRY_FILE = r"C:\ORACULO\memory\agent\skill_registry.json"


# =========================
# LOAD
# =========================
def load_registry():

    if not os.path.exists(REGISTRY_FILE):
        return {}

    try:
        with open(REGISTRY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    except Exception:
        return {}


# =========================
# SAVE
# =========================
def save_registry(data):

    with open(REGISTRY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


# =========================
# REGISTER SKILL
# =========================
def register_skill(name, description, layer, tags=None):

    registry = load_registry()

    registry[name] = {

        "description": description,
        "layer": layer,
        "tags": tags or []

    }

    save_registry(registry)


# =========================
# GET ALL SKILLS
# =========================
def get_all_skills():

    return load_registry()


# =========================
# GET ONE SKILL
# =========================
def get_skill(name):

    registry = load_registry()

    return registry.get(name)


# =========================
# FIND BY TAG
# =========================
def find_skills_by_tag(tag):

    registry = load_registry()

    return {

        name: data

        for name, data in registry.items()

        if tag in data.get("tags", [])

    }


# =========================
# CHECK SKILL EXISTS
# =========================
def skill_exists(name):

    registry = load_registry()

    return name in registry
