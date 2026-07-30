import os
import inspect
import importlib

from memory.agent.skill_registry import register_skill, skill_exists


# =========================
# 🔍 DISCOVER FROM MODULE (LEGACY)
# =========================
def discover_module_skills(module_path, layer, tags=None):

    try:
        module = importlib.import_module(module_path)

        for name, obj in inspect.getmembers(module):

            if callable(obj) and not name.startswith("_"):

                if not skill_exists(name):

                    register_skill(
                        name=name,
                        description=obj.__doc__ or "Sem descrição",
                        layer=layer,
                        tags=tags or []
                    )

    except Exception as e:
        print(f"[AUTO-SKILL ERROR] {module_path}: {e}")


# =========================
# 📁 DISCOVER FROM FOLDER (PLUGIN SYSTEM)
# =========================
def discover_folder_skills(folder="skills"):

    if not os.path.exists(folder):
        return

    for file in os.listdir(folder):

        if file.endswith(".py") and not file.startswith("__"):

            module_path = f"skills.{file[:-3]}"

            try:
                module = importlib.import_module(module_path)

                # skill_definition plugin system
                if hasattr(module, "skill_definition"):

                    definition = module.skill_definition()

                    name = definition.get("name")

                    if name and not skill_exists(name):

                        register_skill(
                            name=name,
                            description=definition.get("description", ""),
                            layer="plugin",
                            tags=definition.get("tags", [])
                        )

            except Exception as e:
                print(f"[PLUGIN DISCOVERY ERROR] {module_path}: {e}")


# =========================
# 🚀 RUN AUTO DISCOVERY
# =========================
def run_auto_discovery():

    # legacy support
    discover_module_skills("skills.terminal_skill", "skills", ["system"])
    discover_module_skills("skills.network_skill", "skills", ["network"])
    discover_module_skills("core.router", "core", ["oraculo"])

    # plugin system (NOVO)
    discover_folder_skills("skills")

    print("✔ Auto-skill discovery v2 concluído")
