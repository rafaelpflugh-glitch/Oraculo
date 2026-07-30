import tkinter as tk

from core.lifecycle.personality_cycle import personality_cycle


class PersonalityPanel:

    def __init__(self, parent):

        self.label = tk.Label(

            parent,

            text="PERSONALITY: ...",

            justify="left",

            anchor="w"

        )

        self.label.pack(fill="x")


    def update(self):

        try:

            report = personality_cycle.report()

            personality = report["personality"]

            text = (

                f"PERSONALITY\n"

                f"STYLE: {personality.get('style', '?')}\n"

                f"TONE: {personality.get('tone', '?')}\n"

                f"EVOLUTION: {personality.get('evolution', '?')}"

            )

            self.label.config(

                text=text

            )

        except Exception as e:

            self.label.config(

                text=f"PERSONALITY ERROR\n{e}"

            )