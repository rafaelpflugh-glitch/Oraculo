from core.provider_stats import get_provider_info


# =========================
# SYSTEM STATUS
# =========================
def get_status():

    hermes = get_provider_info("hermes")

    qwen = get_provider_info("qwen")

    return {

        "hermes": hermes,

        "qwen": qwen

    }
