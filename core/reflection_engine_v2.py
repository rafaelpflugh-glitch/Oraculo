# core/reflection_engine_v2.py


class ReflectionEngineV2:

    def __init__(self):

        self.last_reflection = None

    # =================================
    # REFLECT
    # =================================
    def reflect(

        self,

        stimulus,

        emotion

    ):

        reflection = {

            "stimulus":

                stimulus,

            "emotion":

                emotion,

            "importance":

                stimulus.get(

                    "priority",

                    1

                )

        }

        self.last_reflection = reflection

        return reflection

    # =================================
    # REPORT
    # =================================
    def report(self):

        return self.last_reflection


reflection_engine_v2 = (

    ReflectionEngineV2()

)