class IdentityCycle:
    def __init__(self):
        self.identity = {"state": "awake"}

    def report(self):
        return self.identity

identity_cycle = IdentityCycle()
