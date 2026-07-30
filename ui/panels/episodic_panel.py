import tkinter as tk

from core.lifecycle.episodic_cycle import episodic_cycle


class EpisodicPanel:

    def __init__(self, parent):

        self.label = tk.Label(

            parent,

            text="EPISODIC MEMORY: ...",

            justify="left",

            anchor="w"

        )

        self.label.pack(fill="x")


    def update(self):

        try:

            report = episodic_cycle.report()

            episode = report["last_episode"]

            text = (

                "LAST EPISODE\n"

                f"{episode}"

            )

            self.label.config(

                text=text

            )

        except Exception as e:

            self.label.config(

                text=f"EPISODIC ERROR\n{e}"

            )