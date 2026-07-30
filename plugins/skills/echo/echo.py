def echo(user_message):

    text = user_message.lower().strip()

    if text.startswith("echo "):

        return text[5:]

    return None
