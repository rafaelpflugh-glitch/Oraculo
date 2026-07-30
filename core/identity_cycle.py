class IdentityCycle:

    def __init__(self):

        self.identity = {

            "state": "awake"

        }

    # ====================
    # UPDATE
    # ====================
    def update(self, data):

        if isinstance(data, dict):

            self.identity.update(data)

    # ====================
    # REPORT
    # ====================
    def report(self):

        return self.identity

    # ====================
    # RESET
    # ====================
    def reset(self):

        self.identity = {

            "state": "awake"

        }


identity_cycle = IdentityCycle()