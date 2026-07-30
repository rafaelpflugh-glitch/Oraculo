# =====================================
# HEALTH MONITOR
# =====================================

import json


class HealthMonitor:

    def __init__(self):

        self.status = {}

    def update(

        self,

        surgeon_report

    ):

        self.status = {

            "empty_files":

                len(

                    surgeon_report.get(

                        "empty_files",

                        []

                    )

                ),

            "duplicates":

                len(

                    surgeon_report.get(

                        "duplicates",

                        []

                    )

                ),

            "orphans":

                len(

                    surgeon_report.get(

                        "orphans",

                        []

                    )

                )

        }

    def get_status(self):

        return self.status


health_monitor = HealthMonitor()