import json
import os
from datetime import datetime
import time

OBS_FILE = r"C:\ORACULO\memory\agent\observability_log.json"


# =========================
# LOAD LOGS
# =========================
def load_logs():

    if not os.path.exists(OBS_FILE):
        return []

    try:
        with open(OBS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    except Exception:
        return []


# =========================
# CLEAR SCREEN
# =========================
def clear():

    os.system("cls")


# =========================
# RENDER DASHBOARD
# =========================
def render():

    logs = load_logs()

    clear()

    print("🧠 =============================")
    print("   ORÁCULO DASHBOARD (LIVE)")
    print("🧠 =============================\n")

    print(f"📊 Total eventos: {len(logs)}\n")

    last_logs = logs[-10:]

    for log in last_logs:

        print("────────────────────────────")

        print(f"⏱ {log.get('timestamp')}")
        print(f"👤 {log.get('user')}")
        print(f"🧭 ROUTE: {log.get('route')}")

        meta = log.get("metadata")

        if meta:
            print(f"📦 META: {meta}")


# =========================
# LIVE LOOP
# =========================
def run_dashboard():

    print("Iniciando dashboard... (CTRL+C para sair)")

    while True:

        render()

        time.sleep(2)


# =========================
# START
# =========================
if __name__ == "__main__":

    run_dashboard()
