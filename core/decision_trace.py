import time
import json
from pathlib import Path


# =========================
# STORAGE
# =========================
decision_log = []

TRACE_FILE = Path("data/traces.json")


# =========================
# SAVE TRACE TO DISK
# =========================
def save_traces():

    try:

        TRACE_FILE.parent.mkdir(

            parents=True,

            exist_ok=True

        )

        TRACE_FILE.write_text(

            json.dumps(

                decision_log,

                indent=2,

                ensure_ascii=False

            ),

            encoding="utf-8"

        )

    except Exception as e:

        print(f"[TRACE SAVE ERROR] {e}")


# =========================
# LOAD TRACES (NOVO - NECESSÁRIO PRO DASHBOARD)
# =========================
def load_traces():

    if not TRACE_FILE.exists():

        return []

    try:

        return json.loads(

            TRACE_FILE.read_text(

                encoding="utf-8"

            )

        )

    except Exception:

        return []


# =========================
# REGISTRA DECISÃO
# =========================
def log_decision(user_input: str, decision: dict, result: str):

    entry = {

        "input": user_input,

        "decision": decision,

        "result": result,

        "timestamp": time.time()

    }

    decision_log.append(entry)

    save_traces()


# =========================
# EXPLICA ÚLTIMA DECISÃO
# =========================
def explain_last_decision():

    if not decision_log:

        return {

            "status": "empty",

            "message": "Nenhuma decisão registrada."

        }

    last = decision_log[-1]

    return {

        "input": last.get("input"),

        "decision": last.get("decision"),

        "result": last.get("result"),

        "timestamp": last.get("timestamp")

    }


# =========================
# HISTÓRICO
# =========================
def get_decision_history(limit: int = 10):

    return decision_log[-limit:]
