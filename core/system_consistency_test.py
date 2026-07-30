from core.router_master import route_master
from core.governor_layer import governor_layer


TEST_CASES = [
    "explique o que é arquitetura de software",
    "quero um sistema de automação",
    "ping google",
    "como funciona memória do sistema",
    "projeto de IA distribuída"
]


def run_consistency_test():

    results = []

    for t in TEST_CASES:

        proposed = route_master(t)

        final = governor_layer.validate(
            user_input=t,
            proposed_provider=proposed
        )

        results.append({

            "input": t,
            "proposed": proposed,
            "final": final["provider"],
            "blocked": final["blocked"]

        })

    return results


if __name__ == "__main__":

    output = run_consistency_test()

    for r in output:

        print("\n===================")
        print("INPUT:", r["input"])
        print("PROPOSED:", r["proposed"])
        print("FINAL:", r["final"])
        print("BLOCKED:", r["blocked"])