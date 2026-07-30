import json
import os

MEMORY_FILE = r"C:\ORACULO\memory\agent\memory_store.json"

MAX_SHORT_MESSAGES = 10


def load_memory():

    if not os.path.exists(MEMORY_FILE):

        return {}

    with open(MEMORY_FILE, "r", encoding="utf-8") as f:

        return json.load(f)


def save_memory(data):

    with open(MEMORY_FILE, "w", encoding="utf-8") as f:

        json.dump(data, f, indent=4, ensure_ascii=False)


def save_short_term(user_message, response):

    data = load_memory()

    if "short_term" not in data:

        data["short_term"] = []

    data["short_term"].append({

        "user": user_message,
        "assistant": response

    })

    data["short_term"] = data["short_term"][-MAX_SHORT_MESSAGES:]

    save_memory(data)


def get_short_term():

    data = load_memory()

    return data.get("short_term", [])
