import asyncio
import time

from shell.think_engine import think


# =========================
# ASYNC THINK ENGINE
# =========================
async def async_think(
    question: str,
    callback=None
):

    start = time.time()

    loop = asyncio.get_running_loop()

    result = await loop.run_in_executor(

        None,

        think,

        question

    )

    elapsed = time.time() - start

    if callback:

        callback({

            "type": "final",

            "content": result,

            "elapsed": round(elapsed, 3)

        })

    return result


# =========================
# WRAPPER SÍNCRONO
# =========================
def async_think_sync(
    question: str,
    callback=None
):

    return asyncio.run(

        async_think(

            question,

            callback

        )

    )
