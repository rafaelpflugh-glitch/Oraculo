import json
import os
from datetime import datetime


# =========================
# ARCHITECTURE VERSION CONTROL
# ORÁCULO EVOLUTION TRACKER
# =========================
class ArchitectureVersioning:

    def __init__(self):

        self.history_path = "data/evolution/architecture_history.json"

        self.current_version = self.load_current_version()


    # =========================
    # LOAD VERSION HISTORY
    # =========================
    def load_current_version(self):

        if not os.path.exists(self.history_path):

            os.makedirs(os.path.dirname(self.history_path), exist_ok=True)

            initial = {

                "versions": [],

                "current": "0.0.1"

            }

            with open(self.history_path, "w", encoding="utf-8") as f:

                json.dump(initial, f, indent=2)

            return initial


        with open(self.history_path, "r", encoding="utf-8") as f:

            return json.load(f)


    # =========================
    # PROPOSE NEW VERSION
    # =========================
    def propose_version(self, patch_text: str, description: str):

        new_version = self.increment_version()


        proposal = {

            "version": new_version,

            "timestamp": datetime.now().isoformat(),

            "description": description,

            "patch": patch_text,

            "status": "PENDING_APPROVAL"

        }


        self.current_version["versions"].append(proposal)

        self.save()

        return proposal


    # =========================
    # INCREMENT VERSION
    # =========================
    def increment_version(self):

        current = self.current_version["current"]

        major, minor, patch = map(int, current.split("."))


        patch += 1


        return f"{major}.{minor}.{patch}"


    # =========================
    # APPROVE VERSION
    # =========================
    def approve_version(self, version: str):

        for v in self.current_version["versions"]:

            if v["version"] == version:

                v["status"] = "APPROVED"

                self.current_version["current"] = version

                self.save()

                return v

        return None


    # =========================
    # ROLLBACK
    # =========================
    def rollback(self, version: str):

        for v in self.current_version["versions"]:

            if v["version"] == version:

                self.current_version["current"] = version

                self.save()

                return True

        return False


    # =========================
    # SAVE
    # =========================
    def save(self):

        with open(self.history_path, "w", encoding="utf-8") as f:

            json.dump(self.current_version, f, indent=2)


# =========================
# SINGLETON
# =========================
architecture_versioning = ArchitectureVersioning()
