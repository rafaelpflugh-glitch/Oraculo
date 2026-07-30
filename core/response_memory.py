import json
from pathlib import Path


MEMORY_FILE = Path(
    "data/memory/response_memory.json"
)


# =========================
# LOAD
# =========================
def load_response_memory():

    if not MEMORY_FILE.exists():

        MEMORY_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        MEMORY_FILE.write_text(
            "{}",
            encoding="utf-8"
        )

    try:

        return json.loads(

            MEMORY_FILE.read_text(

                encoding="utf-8"

            )

        )

    except Exception:

        return {}


# =========================
# SAVE
# =========================
def save_response_memory(memory):

    MEMORY_FILE.write_text(

        json.dumps(

            memory,

            indent=2,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# GET
# =========================
def get_previous_response(question):

    memory = load_response_memory()

    return memory.get(

        question.lower()

    )


# =========================
# STORE
# =========================
def store_response(

        question,

        answer):

    memory = load_response_memory()

    memory[question.lower()] = answer

    save_response_memory(memory)
