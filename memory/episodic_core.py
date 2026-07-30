# memory/episodic_core.py

from memory.episodic_memory import episodic_memory


class EpisodicCore:

    def __init__(self):

        self.last_episode = None

    # =====================================
    # REGISTER
    # =====================================
    def register(self, event):

        episodic_memory.store(event)

        self.last_episode = event

    # =====================================
    # RECALL
    # =====================================
    def recall(self):

        return episodic_memory.load()

    # =====================================
    # REPORT
    # =====================================
    def report(self):

        return {

            "last_episode": self.last_episode,

            "count":

                len(

                    episodic_memory.load()

                )

        }


episodic_core = EpisodicCore()