
import json
from pathlib import Path

from core.utils.json_safe import safe_load_json


MEMORY_FILE = Path(
    "data/long_term_memory.json"
)


# =========================
# LOAD
# =========================
def load_long_term_memory():

    return safe_load_json(
        MEMORY_FILE,
        []
    )


# =========================
# SAVE
# =========================
def save_long_term_memory(memories):

    MEMORY_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    MEMORY_FILE.write_text(

        json.dumps(

            memories,

            indent=4,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# IMPORT MEMORY
# =========================
def import_memory(

    text,

    category="general",

    importance=5

):

    memories = load_long_term_memory()

    memories.append(

        {

            "text": text,

            "category": category,

            "importance": importance

        }

    )

    save_long_term_memory(

        memories

    )


# =========================
# GET MEMORY
# =========================
def get_memories():

    return load_long_term_memory()

