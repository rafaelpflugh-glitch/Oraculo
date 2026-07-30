import os
import datetime

LOG_PATH = "logs/observability.log"


# =========================
# OBSERVATION LOGGER
# =========================
def log_observation(user_message, label):

    try:

        os.makedirs("logs", exist_ok=True)

        timestamp = datetime.datetime.now().isoformat()

        with open(LOG_PATH, "a", encoding="utf-8") as f:

            f.write(
                f"{timestamp} | OBS | {label} | {user_message}\n"
            )

    except Exception:
        pass


# =========================
# DECISION LOGGER (COMPAT LAYER)
# =========================
def log_decision(user_message, label):

    try:

        os.makedirs("logs", exist_ok=True)

        timestamp = datetime.datetime.now().isoformat()

        with open(LOG_PATH, "a", encoding="utf-8") as f:

            f.write(
                f"{timestamp} | DECISION | {label} | {user_message}\n"
            )

    except Exception:
        pass
