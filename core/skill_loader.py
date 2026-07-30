import importlib
import pkgutil
import skills


def load_skills():

    registry = {}

    print("[SKILL LOADER] iniciando...")

    modules = list(pkgutil.iter_modules(skills.__path__))

    print("[SKILL LOADER] encontrados:", modules)

    for _, module_name, _ in modules:

        print("[SKILL LOADER] carregando:", module_name)

        module = importlib.import_module(
            f"skills.{module_name}"
        )

        # =========================
        # 1. FUNÇÃO run
        # =========================
        if hasattr(module, "run") and callable(module.run):

            registry[module_name] = module

            print("[SKILL LOADER] OK run:", module_name)

        # =========================
        # 2. FUNÇÃO execute
        # =========================
        elif hasattr(module, "execute") and callable(module.execute):

            registry[module_name] = module

            print("[SKILL LOADER] OK execute:", module_name)

        # =========================
        # 3. CLASSE com run/execute
        # =========================
        else:

            found = False

            for attr_name in dir(module):

                obj = getattr(module, attr_name)

                if callable(obj):

                    if hasattr(obj, "run") or hasattr(obj, "execute"):

                        registry[module_name] = obj

                        print("[SKILL LOADER] OK class:", module_name)

                        found = True

                        break

            if not found:

                print("[SKILL LOADER] IGNORADO:", module_name)

    return registry
