import importlib


print("\n[SYSTEM CHECK] iniciando...\n")


MODULES = [

    "core.skill_registry",
    "core.goal_manager",
    "core.memory_intelligence",
    "core.personality_engine",
    "core.tool_ecosystem",
    "core.runtime_core",
    "core.supervisor_layer"

]


def check_system():

    ok = True

    for m in MODULES:

        try:

            importlib.import_module(m)

            print(f"[OK] {m}")

        except Exception as e:

            print(f"[FAIL] {m} -> {e}")

            ok = False

    print("\n[STATUS FINAL]", "OK" if ok else "FAIL")

    return ok


if __name__ == "__main__":

    check_system()
