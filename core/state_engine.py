import json
from pathlib import Path


STATE_FILE = Path(

    "data/state.json"

)


DEFAULT_STATE = {

    "current": "idle",

    "previous": None

}


# =========================
# LOAD
# =========================
def load_state():

    if not STATE_FILE.exists():

        save_state(

            DEFAULT_STATE

        )

        return DEFAULT_STATE.copy()

    try:

        return json.loads(

            STATE_FILE.read_text(

                encoding="utf-8"

            )

        )

    except Exception:

        return DEFAULT_STATE.copy()


# =========================
# SAVE
# =========================
def save_state(state):

    STATE_FILE.write_text(

        json.dumps(

            state,

            indent=4,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# GET CURRENT STATE
# =========================
def get_state():

    state = load_state()

    return state["current"]


# =========================
# CHANGE STATE
# =========================
def set_state(new_state):

    state = load_state()

    previous = state["current"]

    state["previous"] = previous

    state["current"] = new_state

    save_state(

        state

    )


# =========================
# GET PREVIOUS STATE
# =========================
def get_previous_state():

    state = load_state()

    return state["previous"]


# =========================
# IS STATE
# =========================
def is_state(name):

    return get_state() == name
