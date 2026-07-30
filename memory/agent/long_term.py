import json
import os

MEMORY_FILE = r"C:\ORACULO\memory\agent\memory_store.json"


DEFAULT_CATEGORIES = {

    "identity": [],

    "preferences": [],

    "projects": [],

    "philosophy": [],

    "hardware": [],

    "photography": [],

    "oraculo": []

}


def load_memory():

    if not os.path.exists(MEMORY_FILE):

        return {

            "short_term": [],

            "long_term": DEFAULT_CATEGORIES.copy()

        }

    with open(MEMORY_FILE, "r", encoding="utf-8") as f:

        return json.load(f)


def save_memory(data):

    with open(MEMORY_FILE, "w", encoding="utf-8") as f:

        json.dump(

            data,

            f,

            indent=4,

            ensure_ascii=False

        )


def ensure_categories():

    data = load_memory()

    if "long_term" not in data:

        data["long_term"] = DEFAULT_CATEGORIES.copy()

    for category in DEFAULT_CATEGORIES:

        if category not in data["long_term"]:

            data["long_term"][category] = []

    save_memory(data)


def add_long_term(category, value):

    ensure_categories()

    data = load_memory()

    memories = data["long_term"][category]

    if value not in memories:

        memories.append(value)

    save_memory(data)


def get_long_term():

    ensure_categories()

    data = load_memory()

    return data["long_term"]
