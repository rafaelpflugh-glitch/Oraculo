# core/stimulus_engine.py

from datetime import datetime


class StimulusEngine:

    def __init__(self):

        self.last_stimulus = None

        self.history = []

    # =================================
    # RECEIVE STIMULUS
    # =================================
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

        self.history.append(

            stimulus

        )

        return stimulus

    # =================================
    # REPORT
    # =================================
    def report(self):

        return {

            "last":

                self.last_stimulus,

            "count":

                len(

                    self.history

                )

        }


stimulus_engine = StimulusEngine()