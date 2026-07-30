import os
import importlib.util


PLUGIN_FOLDER = r"C:\ORACULO\plugins"


def load_plugins():

    plugins = []

    if not os.path.exists(PLUGIN_FOLDER):

        return plugins

    for filename in os.listdir(PLUGIN_FOLDER):

        # carrega apenas plugins
        if not filename.endswith("_plugin.py"):

            continue

        path = os.path.join(

            PLUGIN_FOLDER,

            filename

        )

        module_name = filename[:-3]

        try:

            spec = importlib.util.spec_from_file_location(

                module_name,

                path

            )

            module = importlib.util.module_from_spec(spec)

            spec.loader.exec_module(module)

            plugins.append(module)

        except Exception as e:

            print(

                f"Erro carregando {filename}: {e}"

            )

    return plugins
