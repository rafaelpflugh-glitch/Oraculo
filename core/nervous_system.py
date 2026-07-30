# core/nervous_system.py

from datetime import datetime


class NervousSystem:

    def __init__(self):

        self.last_stimulus = None

        self.stimulus_history = []

    # =====================================
    # RECEIVE STIMULUS
    # =====================================
    def receive(

        self,

        source,

        content,

        priority=1

    ):

        stimulus = {

            "timestamp":

                str(

                    datetime.now()

                ),

            "source":

                source,

            "content":

                content,

            "priority":

                priority

        }

        self.last_stimulus = stimulus

        self.stimulus_history.append(

            stimulus

        )

        return stimulus

    # =====================================
    # REPORT
    # =====================================
    def report(self):

        return {

            "last":

                self.last_stimulus,

            "count":

                len(

                    self.stimulus_history

                )

        }


nervous_system = NervousSystem()