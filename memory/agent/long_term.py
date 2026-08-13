# =====================================================
# ORÁCULO
# LONG TERM MEMORY
# Memória persistente de longo prazo
# =====================================================

import json
import os


# =====================================================
# STORAGE
# =====================================================

MEMORY_FILE = r"C:\ORACULO\memory\agent\memory_store.json"


# =====================================================
# CATEGORIAS PADRÃO
# =====================================================

DEFAULT_CATEGORIES = {
    "identity": [],
    "preferences": [],
    "projects": [],
    "philosophy": [],
    "hardware": [],
    "photography": [],
    "oraculo": [],
    "automation": [],
}


# =====================================================
# LOAD
# =====================================================

def load_memory():

    if not os.path.exists(MEMORY_FILE):

        return {
            "short_term": [],
            "long_term": {
                category: list(values)
                for category, values in DEFAULT_CATEGORIES.items()
            }
        }

    try:

        with open(
            MEMORY_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            return json.load(f)

    except Exception:

        return {
            "short_term": [],
            "long_term": {
                category: list(values)
                for category, values in DEFAULT_CATEGORIES.items()
            }
        }


# =====================================================
# SAVE
# =====================================================

def save_memory(data):

    directory = os.path.dirname(MEMORY_FILE)

    if directory:
        os.makedirs(
            directory,
            exist_ok=True
        )

    with open(
        MEMORY_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )


# =====================================================
# ENSURE CATEGORIES
# =====================================================

def ensure_categories():

    data = load_memory()

    if "short_term" not in data:
        data["short_term"] = []

    if "long_term" not in data:
        data["long_term"] = {}

    for category, values in DEFAULT_CATEGORIES.items():

        if category not in data["long_term"]:

            data["long_term"][category] = list(values)

    save_memory(data)

    return data


# =====================================================
# ADD LONG TERM
# =====================================================

def add_long_term(category, value):

    data = ensure_categories()

    if not category:
        return False

    if value is None:
        return False

    category = str(category).strip()
    value = str(value).strip()

    if not category or not value:
        return False

    if category not in data["long_term"]:

        data["long_term"][category] = []

    memories = data["long_term"][category]

    if value not in memories:

        memories.append(value)

        save_memory(data)

    return True


# =====================================================
# COMPATIBILITY API
# =====================================================

def save_long_term(category, content):

    """
    Compatibilidade com o memory_router.

    Mantém a API esperada pelo restante
    do ORÁCULO.
    """

    return add_long_term(
        category=category,
        value=content
    )


# =====================================================
# GET LONG TERM
# =====================================================

def get_long_term():

    data = ensure_categories()

    return data["long_term"]


# =====================================================
# REPORT
# =====================================================

def report():

    data = ensure_categories()

    return {
        "file": MEMORY_FILE,
        "categories": {
            category: len(values)
            for category, values
            in data["long_term"].items()
        },
        "memory": data["long_term"]
    }