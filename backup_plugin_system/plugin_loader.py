import os
import importlib
import inspect


PLUGIN_DIR = r"C:\ORACULO\plugins"


# =========================
# LOAD ALL PLUGINS
# =========================
def load_plugins():

    plugins = {}

    if not os.path.exists(PLUGIN_DIR):
        return plugins

    for folder in os.listdir(PLUGIN_DIR):

        folder_path = os.path.join(PLUGIN_DIR, folder)

        if not os.path.isdir(folder_path):
            continue

        try:
            module_path = f"plugins.{folder}.{folder}"

            module = importlib.import_module(module_path)

            for name, obj in inspect.getmembers(module):

                if callable(obj) and not name.startswith("_"):

                    plugins[name] = obj

        except Exception as e:

            print(f"[PLUGIN ERROR] {folder}: {e}")

    return plugins
