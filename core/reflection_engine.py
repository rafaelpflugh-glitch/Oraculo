import json
from pathlib import Path

from core.decision_trace import get_decision_history


REFLECTION_FILE = Path(

    "data/reflection/daily_reflection.json"

)


# =========================
# LOAD
# =========================
def load_reflections():

    if not REFLECTION_FILE.exists():

        REFLECTION_FILE.parent.mkdir(

            parents=True,

            exist_ok=True

        )

        REFLECTION_FILE.write_text(

            "[]",

            encoding="utf-8"

        )

    try:

        return json.loads(

            REFLECTION_FILE.read_text(

                encoding="utf-8"

            )

        )

    except:

        return []


# =========================
# SAVE
# =========================
def save_reflections(reflections):

    REFLECTION_FILE.write_text(

        json.dumps(

            reflections,

            indent=2,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# REFLECT
# =========================
def reflect():

    history = get_decision_history(

        limit=20

    )

    reflections = load_reflections()

    entry = {

        "events": len(history),

        "summary":

            f"{len(history)} decisões analisadas."

    }

    reflections.append(entry)

    save_reflections(reflections)

    return entry
