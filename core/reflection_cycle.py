class ReflectionCycle:

    def __init__(self):

        self.reflections = []

    def update(self, reflection):

        self.reflections.append(reflection)

    def report(self):

        return {

            "reflections": self.reflections

        }

    def reset(self):

        self.reflections = []


reflection_cycle = ReflectionCycle()