import tkinter as tk

from core.lifecycle.reflection_cycle import reflection_cycle


class ReflectionPanel:

    def __init__(self, parent):

        self.label = tk.Label(

            parent,

            text="REFLECTIONS: ...",

            justify="left",

            anchor="w"

        )

        self.label.pack(fill="x")


    def update(self):

        try:

            report = reflection_cycle.report()

            suggestions = report.get(

                "suggestions",

                []

            )

            text = (

                "SELF REWRITER\n"

                f"SUGGESTIONS: {len(suggestions)}"

            )

            self.label.config(

                text=text

            )

        except Exception as e:

            self.label.config(

                text=f"REFLECTION ERROR\n{e}"

            )