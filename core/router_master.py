from core.feedback_analyzer import analyze_system
from core.provider_stats import load_stats

from core.governor_layer import governor


# =========================
# ROUTER MASTER
# ORÁCULO CENTRAL
# =========================
def route_master(user_input: str):

    text = user_input.lower()

    stats = load_stats()

    analysis = analyze_system()

    # =========================
    # BASE DECISION
    # =========================
    base_provider = None

    # arquitetura → hermes
    if any(

        w in text

        for w in [

            "arquitetura",
            "sistema",
            "design",
            "projeto"

        ]

    ):

        base_provider = "hermes"

    # explicações → qwen
    elif any(

        w in text

        for w in [

            "explique",
            "como funciona",
            "por que",
            "o que é"

        ]

    ):

        base_provider = "qwen"

    # fallback por performance
    else:

        best = analysis.get(
            "best_provider"
        )

        fastest = analysis.get(
            "fastest_provider"
        )

        if fastest and len(text) < 50:

            base_provider = fastest

        elif best:

            base_provider = best

        else:

            base_provider = "qwen"

    # =========================
    # GOVERNOR LAYER
    # =========================
    decision = governor.validate(

        user_input=user_input,

        proposed_provider=base_provider

    )

    # =========================
    # RETORNO PADRONIZADO
    # =========================
    return {

        "provider": decision["provider"],

        "reason": decision["reason"],

        "original_provider": base_provider,

        "meta": {

            "blocked": decision["blocked"],

            "overrides": decision["overrides"]

        }

    }