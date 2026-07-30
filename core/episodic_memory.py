import json
from pathlib import Path
from datetime import datetime


EPISODIC_FILE = Path(

    "data/episodic_memory.json"

)


# =========================
# LOAD
# =========================
def load_episodes():

    if not EPISODIC_FILE.exists():

        save_episodes([])

        return []

    try:

        return json.loads(

            EPISODIC_FILE.read_text(

                encoding="utf-8"

            )

        )

    except Exception:

        return []


# =========================
# SAVE
# =========================
def save_episodes(episodes):

    EPISODIC_FILE.write_text(

        json.dumps(

            episodes,

            indent=4,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# ADD EPISODE
# =========================
def add_episode(

    title,

    description,

    importance=5,

    category="general"

):

    episodes = load_episodes()

    episodes.append(

        {

            "timestamp": datetime.utcnow().isoformat(),

            "title": title,

            "description": description,

            "importance": importance,

            "category": category

        }

    )

    save_episodes(

        episodes

    )


# =========================
# GET ALL
# =========================
def get_episodes():

    return load_episodes()


# =========================
# MOST IMPORTANT
# =========================
def get_important_episodes(

    limit=10

):

    episodes = load_episodes()

    episodes.sort(

        key=lambda x:

        x.get(

            "importance",

            5

        ),

        reverse=True

    )

    return episodes[:limit]
