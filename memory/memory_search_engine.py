from pathlib import Path
from core.utils.json_safe import safe_load_json

FILE = Path("data/memory/memory.json")

DEFAULT = []


def load_memory():

    return safe_load_json(
        FILE,
        DEFAULT
    )


def search_memories(question: str, limit=5):

    memory = load_memory()

    q = question.lower()

    scored = []

    for m in memory:

        text = m.get("text", "").lower()

        score = sum(1 for w in q.split() if w in text)

        if score > 0:

            scored.append((score, m))

    scored.sort(reverse=True, key=lambda x: x[0])

    return [x[1] for x in scored[:limit]]
