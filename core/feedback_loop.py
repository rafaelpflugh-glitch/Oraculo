from core.provider_stats import load_stats, save_stats


# =========================
# FEEDBACK LOOP (AUTO-LEARNING)
# =========================
def register_feedback(provider: str, success: bool, latency: float):

    stats = load_stats()

    if provider not in stats:

        stats[provider] = {

            "calls": 0,
            "errors": 0,
            "total_time": 0,
            "quality_score": 0

        }

    stats[provider]["calls"] += 1
    stats[provider]["total_time"] += latency

    if not success:

        stats[provider]["errors"] += 1

        stats[provider]["quality_score"] -= 1

    else:

        stats[provider]["quality_score"] += 1

    save_stats(stats)


# =========================
# SIMPLE QUALITY ESTIMATOR
# =========================
def estimate_quality(result: str) -> bool:

    if not result:

        return False

    errors = [

        "error",
        "not found",
        "exception",
        "[MODEL ERROR]",
        "[ORCHESTRATOR ERROR]"

    ]

    text = result.lower()

    return not any(e in text for e in errors)
