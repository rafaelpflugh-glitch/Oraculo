import json
import os

MEMORY_FILE = r"C:\ORACULO\memory\agent\memory_store.json"


def load_memory():

    if not os.path.exists(MEMORY_FILE):

        return {}

    with open(MEMORY_FILE, "r", encoding="utf-8") as f:

        return json.load(f)


def save_memory(data):

    with open(MEMORY_FILE, "w", encoding="utf-8") as f:

        json.dump(data, f, indent=4, ensure_ascii=False)


def save_long_term(category, content):

    data = load_memory()

    if "long_term" not in data:

        data["long_term"] = {}

    if category not in data["long_term"]:

        data["long_term"][category] = []

    data["long_term"][category].append(content)

    save_memory(data)


def get_long_term():

    data = load_memory()

    return data.get("long_term", {})
