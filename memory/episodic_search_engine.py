from pathlib import Path
from core.utils.json_safe import safe_load_json

FILE = Path("data/episodes/episodes.json")

DEFAULT = []


def load_episodes():

    return safe_load_json(FILE, DEFAULT)


# =========================
# EPISODIC CONTEXT BUILDER
# (FUNÇÃO QUE FALTAVA)
# =========================
def build_episodic_context(question: str, limit=5):

    episodes = load_episodes()

    # fallback simples inicial
    relevant = episodes[-limit:]

    return "\n".join(
        f"- {e.get('text', '')}"
        for e in relevant
    )
