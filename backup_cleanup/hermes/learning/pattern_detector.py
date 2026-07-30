def detect_pattern(user_message):

    text = user_message.lower()

    # -------------------------
    # NETWORK
    # -------------------------
    if any(x in text for x in [
        "ip",
        "rede",
        "internet"
    ]):

        return {
            "category": "network",
            "skill": "network_lookup"
        }

    # -------------------------
    # SYSTEM
    # -------------------------
    if any(x in text for x in [
        "cpu",
        "memoria",
        "sistema"
    ]):

        return {
            "category": "system",
            "skill": "system_monitor"
        }

    return None
