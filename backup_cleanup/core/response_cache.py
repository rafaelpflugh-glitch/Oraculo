# =========================
# ⚡ ORÁCULO RESPONSE CACHE
# =========================

import time

CACHE = {}

CACHE_TTL = 300  # 5 minutos


# =========================
# GENERATE KEY
# =========================
def build_cache_key(user_message: str):

    return user_message.lower().strip()


# =========================
# GET CACHE
# =========================
def get_cached_response(user_message: str):

    key = build_cache_key(user_message)

    if key in CACHE:

        entry = CACHE[key]

        # TTL check
        if time.time() - entry["time"] < CACHE_TTL:

            return entry["response"]

        else:

            del CACHE[key]

    return None


# =========================
# SET CACHE
# =========================
def set_cached_response(user_message: str, response: str):

    key = build_cache_key(user_message)

    CACHE[key] = {
        "response": response,
        "time": time.time()
    }
