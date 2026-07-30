import json
from pathlib import Path


CACHE_FILE = Path(
    "data/cache/model_cache.json"
)


# =========================
# LOAD CACHE
# =========================
def load_cache():

    if not CACHE_FILE.exists():

        CACHE_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        CACHE_FILE.write_text(
            "{}",
            encoding="utf-8"
        )

    try:

        return json.loads(

            CACHE_FILE.read_text(
                encoding="utf-8"
            )

        )

    except:

        return {}


# =========================
# SAVE CACHE
# =========================
def save_cache(cache):

    CACHE_FILE.write_text(

        json.dumps(
            cache,
            indent=2,
            ensure_ascii=False
        ),

        encoding="utf-8"

    )


# =========================
# GET
# =========================
def get_cached_response(key):

    cache = load_cache()

    return cache.get(key)


# =========================
# SET
# =========================
def cache_response(key, response):

    cache = load_cache()

    cache[key] = response

    save_cache(cache)
