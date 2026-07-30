import importlib


# =========================
# SAFE IMPORT
# =========================
def safe_import(module_path: str):

    try:

        return importlib.import_module(module_path)

    except Exception as e:

        print(f"[SAFE IMPORT ERROR] {module_path}: {e}")

        return None
