import tkinter as tk

from core.lifecycle.heartbeat import heartbeat


class HeartbeatPanel:

    def __init__(self, parent):

        self.label = tk.Label(

            parent,

            text="HEARTBEAT: ...",

            justify="left",

            anchor="w"

        )

        self.label.pack(fill="x")


    def update(self):

        try:

            report = heartbeat.report()

            text = (

                "HEARTBEAT\n"

                f"CYCLES: {report.get('cycles', '?')}\n"

                f"LAST: {report.get('last_heartbeat', '?')}"

            )

            self.label.config(

                text=text

            )

        except Exception as e:

            self.label.config(

                text=f"HEARTBEAT ERROR\n{e}"

            )