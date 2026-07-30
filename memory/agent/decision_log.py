import json
import os
from datetime import datetime

LOG_FILE = r"C:\ORACULO\memory\agent\decision_log.json"


def load_logs():

    if not os.path.exists(LOG_FILE):
        return []

    with open(LOG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_logs(data):

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def log_decision(user_message, path, metadata=None):

    logs = load_logs()

    logs.append({

        "timestamp": datetime.now().isoformat(),
        "user_message": user_message,
        "decision_path": path,
        "metadata": metadata or {}

    })

    # mantém histórico controlado
    logs = logs[-200:]

    save_logs(logs)
