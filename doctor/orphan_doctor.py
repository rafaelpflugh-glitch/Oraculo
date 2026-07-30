from pathlib import Path


def run():

    orphans = []

    for file in Path(".").rglob("*.py"):

        if "__pycache__" in str(file):

            continue

        if file.name == "__init__.py":

            continue

        if file.stat().st_size == 0:

            continue

        imported = False

        name = file.stem

        for other in Path(".").rglob("*.py"):

            if other == file:

                continue

            try:

                txt = other.read_text(
                    encoding="utf-8",
                    errors="ignore"
                )

                if name in txt:

                    imported = True
                    break

            except:
                pass

        if not imported:

            orphans.append(str(file))

    return orphans