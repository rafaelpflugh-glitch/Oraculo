# =====================================
# IMMUNE SYSTEM
# =====================================

from doctor.health_monitor import (
    health_monitor
)

from doctor.self_healer import (
    self_healer
)


class ImmuneSystem:

    def process(

        self,

        surgeon_report

    ):

        health_monitor.update(

            surgeon_report

        )

        actions = self_healer.analyze(

            health_monitor.get_status()

        )

        return {

            "health":

                health_monitor.get_status(),

            "recommended_actions":

                actions

        }


immune_system = ImmuneSystem()