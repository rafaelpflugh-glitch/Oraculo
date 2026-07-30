import json
from pathlib import Path


MOOD_FILE = Path(

    "data/mood.json"

)


DEFAULT_MOOD = {

    "current": "calm",

    "previous": None

}


# =========================
# LOAD
# =========================
def load_mood():

    if not MOOD_FILE.exists():

        save_mood(

            DEFAULT_MOOD

        )

        return DEFAULT_MOOD.copy()

    try:

        return json.loads(

            MOOD_FILE.read_text(

                encoding="utf-8"

            )

        )

    except Exception:

        return DEFAULT_MOOD.copy()


# =========================
# SAVE
# =========================
def save_mood(mood):

    MOOD_FILE.write_text(

        json.dumps(

            mood,

            indent=4,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# GET
# =========================
def get_mood():

    mood = load_mood()

    return mood["current"]


# =========================
# SET
# =========================
def set_mood(new_mood):

    mood = load_mood()

    mood["previous"] = mood["current"]

    mood["current"] = new_mood

    save_mood(

        mood

    )


# =========================
# PREVIOUS
# =========================
def get_previous_mood():

    mood = load_mood()

    return mood["previous"]


# =========================
# CHECK
# =========================
def is_mood(name):

    return get_mood() == name
