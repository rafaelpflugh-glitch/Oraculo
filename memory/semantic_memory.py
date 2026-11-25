class SemanticMemory:
    def __init__(self):
        self.data = {}

    def load(self):
        return self.data

    def store(self, key, value):
        self.data[key] = value

    def report(self):
        return {
            "size": len(self.data)
        }


semantic_memory = SemanticMemory()


def load_semantic_memory():
    return []
