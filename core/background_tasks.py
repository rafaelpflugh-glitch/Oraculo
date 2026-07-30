from concurrent.futures import ThreadPoolExecutor


# =========================
# BACKGROUND TASK POOL
# =========================
_executor = ThreadPoolExecutor(
    max_workers=4
)


# =========================
# EXECUTAR EM SEGUNDO PLANO
# =========================
def run_background_task(
    function,
    *args,
    **kwargs
):

    try:

        return _executor.submit(
            function,
            *args,
            **kwargs
        )

    except Exception:

        return None
