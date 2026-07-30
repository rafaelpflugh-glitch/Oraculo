# =====================================
# AUTONOMOUS SCHEDULER
# =====================================


class AutonomousScheduler:

    def schedule(

        self,

        goals

    ):

        tasks = []

        for g in goals:

            tasks.append(

                {

                    "task":

                        g["goal"],

                    "state":

                        "waiting"

                }

            )

        return tasks


autonomous_scheduler = AutonomousScheduler()