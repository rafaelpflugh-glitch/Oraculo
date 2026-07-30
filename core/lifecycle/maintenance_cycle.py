import os
from datetime import datetime

from core.system_evolver import evolve_system
from core.self_observer import self_observer


# =========================
# MAINTENANCE CYCLE
# =========================
class MaintenanceCycle:

    def __init__(self):

        self.last_maintenance = None

    # =========================
    # SYSTEM HEALTH
    # =========================
    def health_check(self):

        observer = self_observer.report()

        evolution = evolve_system()

        return {

            "observer": observer,

            "evolution": evolution

        }

    # =========================
    # SNAPSHOT
    # =========================
    def create_snapshot(self):

        timestamp = datetime.now().strftime(

            "%Y%m%d_%H%M%S"

        )

        filename = (

            f"data/evolution/snapshots/"

            f"snapshot_{timestamp}.txt"

        )

        os.makedirs(

            "data/evolution/snapshots",

            exist_ok=True

        )

        with open(

            filename,

            "w",

            encoding="utf-8"

        ) as f:

            f.write(

                f"Snapshot criado em {timestamp}"

            )

        return filename

    # =========================
    # MAINTENANCE
    # =========================
    def run(self):

        self.last_maintenance = {

            "health":

                self.health_check(),

            "snapshot":

                self.create_snapshot()

        }

        return self.last_maintenance

    # =========================
    # REPORT
    # =========================
    def report(self):

        return {

            "last_maintenance":

                self.last_maintenance

        }


# =========================
# SINGLETON
# =========================
maintenance_cycle = MaintenanceCycle()