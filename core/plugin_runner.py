# =========================
# PLUGIN RUNNER
# =========================

from core.plugin_registry import get_registry


def run_plugin(user_message):

    registry = get_registry()

    for plugin in registry.values():

        try:

            if hasattr(plugin, "can_handle"):

                if plugin.can_handle(user_message):

                    return plugin.run(user_message)

        except Exception as e:

            print(

                f"Erro no plugin {plugin}: {e}"

            )

    return None
