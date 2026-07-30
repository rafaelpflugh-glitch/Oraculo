import tkinter as tk

from core.governor_layer import governor


class HealthPanel:

    def __init__(self, parent):

        self.label = tk.Label(

            parent,

            text="HEALTH: ...",

            justify="left",

            anchor="w"

        )

        self.label.pack(fill="x")


    def update(self):

        try:

            report = governor.report()

            health = report["health"]

            providers = report["providers"]

            text = (
                f"HEALTH: {health['status']}\n"
                f"SCORE: {health['health_score']}\n"
                f"BEST PROVIDER: {providers['best_provider']}\n"
                f"FASTEST PROVIDER: {providers['fastest_provider']}"
            )

            self.label.config(

                text=text

            )

        except Exception as e:

            self.label.config(

                text=f"HEALTH ERROR:\n{e}"

            )