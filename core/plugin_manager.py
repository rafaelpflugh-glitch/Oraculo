import os
import importlib


SKILL_DIR = r"C:\ORACULO\skills"


# =========================
# LOAD SKILLS
# =========================
def load_plugins():

    plugins = {}

    if not os.path.exists(SKILL_DIR):
        return plugins

    for file in os.listdir(SKILL_DIR):

        if not file.endswith(".py"):
            continue

        if file.startswith("__"):
            continue

        module_name = file.replace(".py", "")

        try:

            module = importlib.import_module(
                f"skills.{module_name}"
            )

            if hasattr(module, "skill_definition"):

                plugins[module_name] = {
                    "meta": module.skill_definition(),
                    "module": module
                }

        except Exception as e:

            print(
                f"[PLUGIN LOAD ERROR] {module_name}: {e}"
            )

    return plugins


# =========================
# MATCH
# =========================
def select_best_plugin(user_message):

    plugins = load_plugins()

    text = user_message.lower()

    best_plugin = None
    best_score = 0

    for plugin_name, plugin_data in plugins.items():

        meta = plugin_data["meta"]

        score = 0

        for tag in meta.get("tags", []):

            if tag.lower() in text:

                score += 1

        if score > best_score:

            best_score = score
            best_plugin = plugin_data

    return best_plugin


# =========================
# EXECUTE
# =========================
def run_plugin(user_message):

    plugin = select_best_plugin(
        user_message
    )

    if not plugin:
        return None

    module = plugin["module"]

    if not hasattr(module, "execute"):
        return None

    try:

        return module.execute(
            user_message
        )

    except Exception as e:

        return f"[PLUGIN ERROR] {e}"
