import tkinter as tk

from core.self_evolution_controller import (
    self_evolution_controller
)


class EvolutionPanel:

    def __init__(self, root):

        self.label = tk.Label(

            root,

            text="EVOLUTION",

            justify="left",

            anchor="w"

        )

        self.label.pack(fill="x")

    def update(self):

        try:

            applied = self_evolution_controller.applied_changes

            text = "EVOLUTION\n\n"

            text += (

                f"Applied: "

                f"{len(applied)}\n\n"

            )

            if applied:

                last = applied[-1]

                suggestion = last["suggestion"]

                text += (

                    "Última mudança:\n\n"

                )

                text += (

                    f"{suggestion}\n"

                )

            self.label.config(text=text)

        except Exception as e:

            self.label.config(

                text=f"EVOLUTION\n\nERROR:\n{e}"

            )