from core.decision_trace import decision_log
from core.meta_router import meta_route


# =========================
# AUTO REWRITE ENGINE
# =========================
def auto_rewrite():

    if len(decision_log) < 10:
        return {"status": "insufficient_data"}

    # =========================
    # ANALISA PADRÕES META
    # =========================
    strategy_count = {}

    for entry in decision_log:

        decision = entry.get("decision", "")

        if "META_STRATEGY" in decision:

            strategy = decision.split(":")[-1]

            if strategy not in strategy_count:
                strategy_count[strategy] = 0

            strategy_count[strategy] += 1

    if not strategy_count:
        return {"status": "no_meta_data"}

    # =========================
    # IDENTIFICA PROBLEMA
    # =========================
    worst_strategy = min(strategy_count.items(), key=lambda x: x[1])[0]

    best_strategy = max(strategy_count.items(), key=lambda x: x[1])[0]

    # =========================
    # "REWRITE SIMBÓLICO"
    # =========================
    rewrite_rule = {
        "avoid": worst_strategy,
        "prefer": best_strategy,
        "timestamp": __import__("time").time()
    }

    # =========================
    # AQUI É O PONTO CRÍTICO
    # =========================
    # Em um sistema real isso alteraria o comportamento do meta-router
    meta_route.rewrite_policy = rewrite_rule

    return {
        "status": "rewritten",
        "rule": rewrite_rule
    }
