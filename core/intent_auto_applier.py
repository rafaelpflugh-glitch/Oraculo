# =========================
# 🧠 INTENT AUTO APPLIER
# SAFE EVOLUTION LAYER
# =========================

import shutil
import time
import os

from memory.agent.learning.intent_tuner import suggest_intent_updates


INTENT_FILE = "core/intent_engine.py"
BACKUP_DIR = "core/backups"


# =========================
# CREATE BACKUP
# =========================
def create_backup():

    os.makedirs(BACKUP_DIR, exist_ok=True)

    timestamp = int(time.time())

    backup_path = f"{BACKUP_DIR}/intent_engine_{timestamp}.py"

    shutil.copy(INTENT_FILE, backup_path)

    return backup_path


# =========================
# APPLY PATCH SAFELY
# =========================
def apply_patch():

    suggestions = suggest_intent_updates()

    if not suggestions:

        return "Nenhuma melhoria detectada"


    backup = create_backup()

    report = []

    report.append(f"Backup criado: {backup}")

    report.append("")

    report.append("Sugestões detectadas:")

    for s in suggestions:

        report.append(
            f"- {s['intent']} (score {s['confidence']})"
        )


    report.append("")

    report.append("⚠️ Nenhuma alteração automática aplicada ainda (modo seguro ativo)")

    return "\n".join(report)


# =========================
# SAFE EXECUTION ENTRY
# =========================
def run_auto_applier():

    try:

        return apply_patch()

    except Exception as e:

        return f"Erro no auto_applier: {e}"
