# core/dream_consolidator.py

from core.dream_engine import (
    dream_engine
)


class DreamConsolidator:

    def __init__(self):

        self.dream_history = []

    # =====================================
    # CONSOLIDATE
    # =====================================
    def consolidate(self):

        dream = (

            dream_engine.dream()

        )

        self.dream_history.append(

            dream

        )

        return dream

    # =====================================
    # REPORT
    # =====================================
    def report(self):

        return self.dream_history


dream_consolidator = DreamConsolidator()