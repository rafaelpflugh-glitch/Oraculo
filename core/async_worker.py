# =========================
# ⚡ ORÁCULO ASYNC WORKER
# =========================

import asyncio
from concurrent.futures import ThreadPoolExecutor

_executor = ThreadPoolExecutor(max_workers=8)


# =========================
# EXECUTOR GENÉRICO
# =========================
def run_async(task, *args, **kwargs):

    loop = asyncio.get_event_loop()

    return loop.run_in_executor(
        _executor,
        lambda: task(*args, **kwargs)
    )


# =========================
# FIRE AND FORGET
# =========================
def fire_and_forget(task, *args, **kwargs):

    try:
        run_async(task, *args, **kwargs)
    except:
        pass
