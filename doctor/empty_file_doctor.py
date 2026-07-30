from pathlib import Path


def run():

    empty_files = []

    for file in Path(".").rglob("*"):

        if file.is_file():

            try:

                if file.stat().st_size == 0:

                    empty_files.append(str(file))

            except:
                pass

    return empty_files