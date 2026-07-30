import time


# =========================
# TASK
# =========================
class ScheduledTask:

    def __init__(

        self,

        name,

        interval,

        callback

    ):

        self.name = name

        self.interval = interval

        self.callback = callback

        self.last_run = 0


# =========================
# SCHEDULER
# =========================
class Scheduler:

    def __init__(self):

        self.tasks = []

    # =========================
    # ADD TASK
    # =========================
    def add_task(

        self,

        name,

        interval,

        callback

    ):

        self.tasks.append(

            ScheduledTask(

                name,

                interval,

                callback

            )

        )

    # =========================
    # RUN PENDING
    # =========================
    def run_pending(self):

        now = time.time()

        for task in self.tasks:

            if now - task.last_run >= task.interval:

                try:

                    task.callback()

                except Exception as e:

                    print(

                        f"[SCHEDULER ERROR {task.name}] {e}"

                    )

                task.last_run = now


# =========================
# GLOBAL INSTANCE
# =========================
scheduler = Scheduler()
