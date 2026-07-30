from core.event_bus import emit

from core.architecture_reflector import inspect_system

from core.provider_stats import get_all_provider_stats


# =========================
# BACKGROUND CYCLE
# =========================
def background_cycle():

    emit(

        "background_cycle"

    )

    print(

        "[BACKGROUND] ciclo executado"

    )


# =========================
# ARCHITECTURE CYCLE
# =========================
def architecture_cycle():

    stats = get_all_provider_stats()

    reflection = inspect_system(

        stats=stats

    )

    emit(

        "architecture_warning",

        reflection

    )

    print(

        "[ARCHITECTURE] reflexão concluída"

    )

    if reflection["suggestions"]:

        print()

        print("=== REFLECTION ===")

        for item in reflection["suggestions"]:

            print(

                f"{item['area']} -> {item['suggestion']}"

            )

        print()


# =========================
# META CYCLE
# =========================
def meta_cycle():

    emit(

        "meta_alert"

    )

    print(

        "[META] reflexão profunda executada"

    )
