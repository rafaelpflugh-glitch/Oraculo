import importlib
import os

SKILL_DIR = r"C:\ORACULO\skills"


# =========================
# 🔌 LOAD PLUGINS
# =========================
def load_plugins():

    plugins = {}

    for file in os.listdir(SKILL_DIR):

        if file.endswith(".py"):

            module_name = file.replace(".py", "")

            module_path = f"skills.{module_name}"

            module = importlib.import_module(module_path)

            if hasattr(module, "skill_definition"):

                plugins[module_name] = module.skill_definition()

    return plugins


# =========================
# 🎯 MATCH BEST PLUGIN
# =========================
def select_best_plugin(user_message, plugins):

    best = None
    best_score = 0

    text = user_message.lower()

    for name, plugin in plugins.items():

        score = 0

        for tag in plugin.get("tags", []):

            if tag in text:

                score += 1

        if score > best_score:

            best_score = score
            best = plugin

    return best
