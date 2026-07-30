import json
import os


AGENT_MEMORY_FILE = r"C:\ORACULO\memory\agent\agent_memory.json"


# =========================
# LOAD
# =========================
def load_agent_memory():

    if not os.path.exists(AGENT_MEMORY_FILE):

        return {}

    with open(

        AGENT_MEMORY_FILE,

        "r",

        encoding="utf-8"

    ) as f:

        return json.load(f)


# =========================
# SAVE
# =========================
def save_agent_memory(data):

    with open(

        AGENT_MEMORY_FILE,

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
# SET FACT
# =========================
def set_fact(key, value):

    data = load_agent_memory()

    data[key] = value

    save_agent_memory(data)


# =========================
# GET FACT
# =========================
def get_fact(key):

    data = load_agent_memory()

    return data.get(key)


# =========================
# GET ALL
# =========================
def get_all_facts():

    return load_agent_memory()
