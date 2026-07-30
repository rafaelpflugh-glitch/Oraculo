# ==========================================
# MAGUS STIMULUS ENGINE
# ==========================================

from datetime import datetime


class StimulusEngine:

    def process(
        self,
        content: str,
        source: str = "user",
        priority: int = 5
    ):

        return {

            "timestamp": str(datetime.now()),

            "source": source,

            "content": content,

            "priority": priority

        }


stimulus_engine = StimulusEngine()