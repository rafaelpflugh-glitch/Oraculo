# core/emotion_layer.py


class EmotionLayer:

    def __init__(self):

        self.current_emotion = "neutral"

    # =================================
    # PROCESS STIMULUS
    # =================================
    def process(

        self,

        stimulus

    ):

        priority = stimulus.get(

            "priority",

            1

        )

        if priority >= 8:

            self.current_emotion = "alert"

        elif priority >= 5:

            self.current_emotion = "focused"

        else:

            self.current_emotion = "calm"

        return self.current_emotion

    # =================================
    # REPORT
    # =================================
    def report(self):

        return {

            "emotion":

                self.current_emotion

        }


emotion_layer = EmotionLayer()