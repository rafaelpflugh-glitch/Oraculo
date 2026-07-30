import tkinter as tk

from memory.semantic_memory import semantic_memory


class SemanticPanel:

    def __init__(self, root):

        self.label = tk.Label(

            root,

            text="SEMANTIC MEMORY",

            justify="left",

            anchor="w"

        )

        self.label.pack(fill="x")

    def update(self):

        try:

            memory = semantic_memory.load()

            text = "SEMANTIC MEMORY\n\n"

            for key, value in memory.items():

                text += f"{key}: {value}\n"

            self.label.config(text=text)

        except Exception as e:

            self.label.config(

                text=f"SEMANTIC MEMORY\n\nERROR:\n{e}"

            )