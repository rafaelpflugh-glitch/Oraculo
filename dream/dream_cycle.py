from core.event_bus import emit

from dream.memory_consolidator import (

    consolidate_memory

)


# ==========================
# DREAM CYCLE
# ==========================
def run_dream_cycle():

    print()

    print(

        "[DREAM] iniciando"

    )

    # =========================
    # CONSOLIDAÇÃO
    # =========================
    consolidate_memory()

    # =========================
    # EVENTO
    # =========================
    emit(

        "dream_cycle"

    )

    print(

        "[DREAM] finalizado"

    )

    print()
