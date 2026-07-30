import tkinter as tk

from core.lifecycle.identity_cycle import identity_cycle


class IdentityPanel:

    def __init__(self, parent):

        self.label = tk.Label(

            parent,

            text="IDENTITY: ...",

            justify="left",

            anchor="w"

        )

        self.label.pack(fill="x")


    def update(self):

        try:

            report = identity_cycle.report()

            identity = report["identity"]

            text = (

                f"IDENTITY\n"

                f"NAME: {identity.get('name', 'UNKNOWN')}\n"

                f"VERSION: {identity.get('version', '?')}\n"

                f"TRAITS: {identity.get('traits', [])}"

            )

            self.label.config(

                text=text

            )

        except Exception as e:

            self.label.config(

                text=f"IDENTITY ERROR\n{e}"

            )