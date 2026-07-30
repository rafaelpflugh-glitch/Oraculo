# =====================================
# SELF HEALER
# =====================================


class SelfHealer:

    def analyze(

        self,

        health

    ):

        actions = []

        if health["duplicates"] > 50:

            actions.append(

                "duplicate_cleanup"

            )

        if health["orphans"] > 50:

            actions.append(

                "orphan_analysis"

            )

        return actions


self_healer = SelfHealer()