import random

from core.event_bus import emit

from core.provider_stats import (
    get_all_provider_stats
)

from core.architecture_reflector import (
    inspect_system
)

from core.curiosity_engine import (
    generate_curiosity
)

from core.self_optimizer_real import (
    optimize_system
)


# =========================
# BACKGROUND OBSERVER
# =========================
def observe_system():

    # =========================
    # STATS
    # =========================
    stats = get_all_provider_stats()

    # =========================
    # REFLECTION
    # =========================
    reflection = inspect_system(

        stats=stats

    )

    emit(

        "system_observation",

        reflection

    )

    # =========================
    # WARNINGS
    # =========================
    if reflection["suggestions"]:

        emit(

            "architecture_warning",

            reflection

        )

        print()

        print(

            "[CONSCIOUSNESS] alterações sugeridas"

        )

        for item in reflection["suggestions"]:

            print(

                f"{item['area']} -> {item['suggestion']}"

            )

        print()

    # =========================
    # CURIOSITY
    # =========================
    try:

        if random.random() < 0.15:

            curiosity = generate_curiosity()

            emit(

                "curiosity",

                curiosity

            )

            print()

            print(

                "[CURIOSITY]"

            )

            print(

                curiosity["question"]

            )

            print()

    except Exception:

        pass

    # =========================
    # SELF OPTIMIZER
    # =========================
    try:

        result = optimize_system()

        if result["suggestions"]:

            print()

            print(

                "[SELF OPTIMIZER]"

            )

            for suggestion in result["suggestions"]:

                print(

                    suggestion

                )

            print()

        else:

            print(

                "[SELF OPTIMIZER] nenhuma ação necessária"

            )

    except Exception:

        pass
