# core/lifecycle/heartbeat.py

import json
import os
import time
from datetime import datetime

STATE_FILE = "data/state/system_state.json"


class Heartbeat:

    def __init__(self):

        self.cycles = 0
        self.last_cycle = None

        self._load_previous_state()

    # =========================
    # RECUPERA ESTADO ANTERIOR
    # =========================
    def _load_previous_state(self):

        if os.path.exists(STATE_FILE):

            try:

                with open(
                    STATE_FILE,
                    "r",
                    encoding="utf-8"
                ) as f:

                    state = json.load(f)

                self.cycles = state.get(
                    "cycles",
                    0
                )

            except Exception:

                self.cycles = 0

    # =========================
    # BATIMENTO DO SISTEMA
    # =========================
    def pulse(self):

        self.cycles += 1

        self.last_cycle = time.time()

        state = {

            "status": "alive",

            "cycles": self.cycles,

            "last_heartbeat": datetime.now().isoformat()

        }

        os.makedirs(
            os.path.dirname(STATE_FILE),
            exist_ok=True
        )

        with open(
            STATE_FILE,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                state,
                f,
                indent=2,
                ensure_ascii=False
            )

        return state

    # =========================
    # STATUS
    # =========================
    def status(self):

        return {

            "cycles": self.cycles,

            "last_cycle": self.last_cycle

        }


heartbeat = Heartbeat()