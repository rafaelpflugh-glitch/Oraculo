import json
from pathlib import Path
from datetime import datetime


EVOLUTION_FILE = Path("data/memory/evolution.json")


# =========================
# LOAD EVOLUTION
# =========================
def load_evolution():

    if not EVOLUTION_FILE.exists():

        EVOLUTION_FILE.parent.mkdir(parents=True, exist_ok=True)

        EVOLUTION_FILE.write_text("[]", encoding="utf-8")

    try:

        return json.loads(
            EVOLUTION_FILE.read_text(encoding="utf-8")
        )

    except Exception:

        return []


# =========================
# SAVE EVOLUTION
# =========================
def save_evolution(data):

    EVOLUTION_FILE.write_text(

        json.dumps(data, indent=2, ensure_ascii=False),

        encoding="utf-8"

    )


# =========================
# REGISTER EXPERIENCE
# =========================
def register_experience(question, answer, decision):

    data = load_evolution()

    data.append({

        "timestamp": datetime.now().isoformat(),

        "question": question,

        "answer": answer,

        "provider": decision.get("provider"),

        "reason": decision.get("reason"),

        "confidence": decision.get("confidence", 0)

    })

    save_evolution(data)
