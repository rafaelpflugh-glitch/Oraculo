from pathlib import Path


def run():

    stats = {}

    stats["python_files"] = len(

        list(

            Path(".").rglob("*.py")

        )

    )

    stats["json_files"] = len(

        list(

            Path(".").rglob("*.json")

        )

    )

    stats["logs"] = len(

        list(

            Path(".").rglob("*.log")

        )

    )

    return stats