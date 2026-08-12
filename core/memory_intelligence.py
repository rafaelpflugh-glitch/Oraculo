import json
from pathlib import Path

MEMORY_FILE = Path("data/memory/runtime_memory.json")


class MemoryIntelligence:

    def __init__(self):
        self.patterns = []

    def analyze(self, episodes):
        pattern = {"episodes": len(episodes)}
        self.patterns.append(pattern)
        return pattern

    def report(self):
        return self.patterns


memory_intelligence = MemoryIntelligence()


# ======================================================
# API DE COMPATIBILIDADE (GENESIS)
# ======================================================

def store_memory(event, result=None, tags=None):

    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)

    if MEMORY_FILE.exists():

        try:
            data = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))

        except Exception:
            data = []

    else:
        data = []

    data.append({

        "event": event,
        "result": result,
        "tags": tags or []

    })

    MEMORY_FILE.write_text(

        json.dumps(data, indent=2, ensure_ascii=False),

        encoding="utf-8"

    )


def load_memory():

    if not MEMORY_FILE.exists():
        return []

    try:

        return json.loads(

            MEMORY_FILE.read_text(encoding="utf-8")

        )

    except Exception:

        return []


def search_memory(text):

    memories = load_memory()

    return [

        m

        for m in memories

        if text.lower() in str(m).lower()

    ]