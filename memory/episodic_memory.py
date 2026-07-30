import json
from pathlib import Path
from datetime import datetime


EPISODE_FILE = Path(
    "data/episodic/episodes.json"
)


# =========================
# LOAD
# =========================
def load_episodes():

    if not EPISODE_FILE.exists():

        EPISODE_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        EPISODE_FILE.write_text(
            "[]",
            encoding="utf-8"
        )

    try:

        return json.loads(

            EPISODE_FILE.read_text(
                encoding="utf-8"
            )

        )

    except Exception:

        return []


# =========================
# SAVE
# =========================
def save_episodes(data):

    EPISODE_FILE.write_text(

        json.dumps(
            data,
            indent=2,
            ensure_ascii=False
        ),

        encoding="utf-8"

    )


# =========================
# ADD EPISODE
# =========================
def add_episode(text):

    episodes = load_episodes()

    episodes.append({

        "timestamp": datetime.now().isoformat(),

        "text": text

    })

    save_episodes(episodes)


# =========================
# LAST EPISODE
# =========================
def get_last_episode():

    episodes = load_episodes()

    if episodes:

        return episodes[-1]

    return None