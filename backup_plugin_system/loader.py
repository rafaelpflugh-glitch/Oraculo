import importlib
import os

from plugins.registry import register_plugin


PLUGIN_FOLDER = os.path.dirname(__file__)


def load_plugins():

    for file in os.listdir(PLUGIN_FOLDER):

        if file.endswith("_plugin.py"):

            module_name = f"plugins.{file[:-3]}"

            module = importlib.import_module(module_name)

            if hasattr(module, "plugin"):

                register_plugin(module.plugin) 
