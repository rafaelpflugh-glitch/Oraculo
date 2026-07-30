# =========================
# PLUGIN REGISTRY V2
# =========================

from core.plugin_loader import load_plugins


PLUGIN_REGISTRY = {}


def build_registry():

    global PLUGIN_REGISTRY

    PLUGIN_REGISTRY = {}

    plugins = load_plugins()

    for plugin in plugins:

        if hasattr(plugin, "PLUGIN_NAME"):

            PLUGIN_REGISTRY[
                plugin.PLUGIN_NAME
            ] = plugin

    return PLUGIN_REGISTRY


def get_registry():

    return PLUGIN_REGISTRY
