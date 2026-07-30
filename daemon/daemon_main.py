
import time

from core.scheduler import scheduler

# =========================
# BACKGROUND BASE
# =========================
from background.background_consciousness import (

    background_cycle,

    architecture_cycle,

    meta_cycle

)

# =========================
# BACKGROUND CONSCIOUSNESS REAL
# =========================
from background.background_consciousness_real import (

    observe_system

)

# =========================
# DREAM CYCLE
# =========================
from dream.dream_cycle import (

    run_dream_cycle

)

# =========================
# EPISODIC INDEXER
# =========================
from background.episodic_indexer import (

    run_episodic_indexing

)


# =========================
# REGISTRO DAS TAREFAS
# =========================

# --------------------------------
# Pulso principal
# --------------------------------
scheduler.add_task(

    "background",

    30,

    background_cycle

)

# --------------------------------
# Observador do sistema
# --------------------------------
scheduler.add_task(

    "observer",

    300,

    observe_system

)

# --------------------------------
# Episodic Indexer
# --------------------------------
scheduler.add_task(

    "episodic_indexing",

    600,

    run_episodic_indexing

)

# --------------------------------
# Reflexão estrutural
# --------------------------------
scheduler.add_task(

    "architecture",

    900,

    architecture_cycle

)

# --------------------------------
# Meta-cognição profunda
# --------------------------------
scheduler.add_task(

    "meta",

    3600,

    meta_cycle

)

# --------------------------------
# Consolidação / sono
# --------------------------------
scheduler.add_task(

    "dream",

    7200,

    run_dream_cycle

)


# =========================
# LOOP PRINCIPAL
# =========================
def start_daemon():

    print()

    print("===================")

    print("ORÁCULO DAEMON")

    print("===================")

    print()

    print("[BACKGROUND]      30 s")

    print("[OBSERVER]        5 min")

    print("[EPISODIC]       10 min")

    print("[ARCHITECTURE]   15 min")

    print("[META]            1 h")

    print("[DREAM]           2 h")

    print()

    while True:

        try:

            scheduler.run_pending()

        except Exception as e:

            print(

                f"[DAEMON ERROR] {e}"

            )

        time.sleep(

            1

        )


if __name__ == "__main__":

    start_daemon()

