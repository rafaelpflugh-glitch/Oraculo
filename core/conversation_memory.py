import json
from pathlib import Path


# =========================
# MEMORY FILE
# =========================
MEMORY_FILE = Path(

    "data/memory/conversation_memory.json"

)

MAX_MEMORY = 10


# =========================
# LOAD MEMORY
# =========================
def load_memory():

    if not MEMORY_FILE.exists():

        MEMORY_FILE.parent.mkdir(

            parents=True,

            exist_ok=True

        )

        with open(

            MEMORY_FILE,

            "w",

            encoding="utf-8"

        ) as f:

            json.dump(

                [],

                f,

                indent=4,

                ensure_ascii=False

            )

    with open(

        MEMORY_FILE,

        "r",

        encoding="utf-8"

    ) as f:

        return json.load(f)


# =========================
# SAVE MEMORY
# =========================
def save_memory(memory):

    with open(

        MEMORY_FILE,

        "w",

        encoding="utf-8"

    ) as f:

        json.dump(

            memory,

            f,

            indent=4,

            ensure_ascii=False

        )


# =========================
# ADD EXCHANGE
# =========================
def add_exchange(question, answer):

    memory = load_memory()

    memory.append({

        "question": question,

        "answer": answer

    })

    memory = memory[-MAX_MEMORY:]

    save_memory(memory)


# =========================
# BUILD CONTEXT
# =========================
def build_context():

    memory = load_memory()

    text = ""

    for item in memory:

        text += (

            f"Usuário: {item['question']}\n"

            f"ORÁCULO: {item['answer']}\n\n"

        )

    return text
