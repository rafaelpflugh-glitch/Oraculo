import json
import os


PREFERENCE_FILE = r"C:\ORACULO\memory\agent\preference_memory.json"


# =========================
# LOAD
# =========================
def load_preferences():

    if not os.path.exists(PREFERENCE_FILE):

        return {}

    try:

        with open(
            PREFERENCE_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            return json.load(f)

    except:

        return {}


# =========================
# SAVE
# =========================
def save_preferences(data):

    with open(
        PREFERENCE_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )


# =========================
# ADD
# =========================
def save_preference(key, value):

    data = load_preferences()

    data[key] = value

    save_preferences(data)


# =========================
# GET
# =========================
def get_preference(key):

    data = load_preferences()

    return data.get(key)


# =========================
# ALL
# =========================
def get_all_preferences():

    return load_preferences()
from memory.agent.preference_memory import save_preference
from memory.agent.preference_memory import get_all_preferences

save_preference(
    "codigo",
    "sempre completo"
)

print(get_all_preferences())
