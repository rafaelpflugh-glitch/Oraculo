import tkinter as tk

from core.lifecycle.goal_cycle import goal_cycle


class GoalsPanel:

    def __init__(self, parent):

        self.label = tk.Label(

            parent,

            text="GOALS: ...",

            justify="left",

            anchor="w"

        )

        self.label.pack(fill="x")


    def update(self):

        try:

            report = goal_cycle.report()

            text = (
                f"ACTIVE GOALS: {report['count']}"
            )

            self.label.config(

                text=text

            )

        except Exception as e:

            self.label.config(

                text=f"GOALS ERROR:\n{e}"

            )