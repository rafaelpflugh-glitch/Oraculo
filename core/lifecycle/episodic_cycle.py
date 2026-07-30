class EpisodicCycle:

    def __init__(self):

        self.events = []

    def update(self, event):

        self.events.append(event)

    def report(self):

        return {

            "events": self.events

        }

    def reset(self):

        self.events = []


episodic_cycle = EpisodicCycle()