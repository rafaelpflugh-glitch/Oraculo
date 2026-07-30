import json
import os


# =========================
# STORAGE PATH
# =========================
MEMORY_FILE = r"C:\ORACULO\memory\agent\memory_store.json"


# =========================
# CARREGAR MEMÓRIA
# =========================
def load_memory():

    if not os.path.exists(MEMORY_FILE):

        return {
            "short_term": [],
            "long_term": [],
            "feedback": [],
            "clusters": []
        }

    with open(MEMORY_FILE, "r", encoding="utf-8") as f:

        return json.load(f)


# =========================
# SALVAR MEMÓRIA
# =========================
def save_memory(memory: dict):

    os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)

    with open(MEMORY_FILE, "w", encoding="utf-8") as f:

        json.dump(memory, f, indent=4, ensure_ascii=False)
