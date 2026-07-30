class ReflectionCycle:
    def __init__(self):
        self.reflections = []

    def report(self):
        return {"reflections": self.reflections}

reflection_cycle = ReflectionCycle()
