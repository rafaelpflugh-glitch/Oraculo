
from memory.episodic_search_engine import (
    load_episodes
)


# =========================
# EPISODIC INDEXER
# =========================
def run_episodic_indexing():

    episodes = load_episodes()

    if not episodes:

        return

    print()

    print(

        "[EPISODIC INDEXER]"

    )

    print(

        f"{len(episodes)} episódios registrados"

    )

    print()

