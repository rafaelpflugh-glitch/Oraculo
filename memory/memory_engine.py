# memory/memory_engine.py

from datetime import datetime


class MemoryEngine:

    def __init__(self):

        self.interactions = []

    # ====================================
    # STORE INTERACTION
    # ====================================
    def store_interaction(

        self,

        input_data,

        intent,

        result

    ):

        self.interactions.append(

            {

                "timestamp": str(datetime.now()),

                "input": input_data,

                "intent": intent,

                "result": result

            }

        )

    # ====================================
    # STORE MEMORY
    # ====================================
    def store(

        self,

        memory

    ):

        self.interactions.append(memory)

    # ====================================
    # SEARCH
    # ====================================
    def search(

        self,

        query=None

    ):

        if query is None:

            return self.interactions

        return [

            m

            for m in self.interactions

            if query.lower()

            in str(m).lower()

        ]

    # ====================================
    # REPORT
    # ====================================
    def report(self):

        return {

            "total_memories":

                len(self.interactions)

        }


memory_engine = MemoryEngine()