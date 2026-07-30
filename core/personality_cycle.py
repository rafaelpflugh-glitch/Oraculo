class PersonalityCycle:

    def __init__(self):

        self.personality = {

            "traits": [

                "curious"

            ]

        }

    def update(self, data):

        if isinstance(data, dict):

            self.personality.update(data)

    def report(self):

        return self.personality

    def reset(self):

        self.personality = {

            "traits": [

                "curious"

            ]

        }


personality_cycle = PersonalityCycle()