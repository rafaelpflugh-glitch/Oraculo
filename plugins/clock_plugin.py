from datetime import datetime


PLUGIN_NAME = "clock"


def can_handle(text):

    text = text.lower()

    return "horas" in text or "que horas" in text


def run(text):

    return datetime.now().strftime(

        "Agora são %H:%M:%S"

    )
