
# memory/autobiographical_memory.py

from datetime import datetime


class AutobiographicalMemory:

    def __init__(self):

        self.events = []

    # =========================
    # ADD EVENT
    # =========================
    def remember(

        self,

        text

    ):

        self.events.append(

            {

                "timestamp":

                    datetime.now().isoformat(),

                "event":

                    text

            }

        )

    # =========================
    # REPORT
    # =========================
    def report(self):

        return self.events[-50:]


autobiographical_memory = (
    AutobiographicalMemory()
)

