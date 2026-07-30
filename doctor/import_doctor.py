from pathlib import Path

REPLACEMENTS = {

    "from memory.memory_engine import memory_engine":
    "from memory.memory_engine import memory_engine",

}


def run():

    fixes = []

    for file in Path(".").rglob("*.py"):

        try:

            text = file.read_text(
                encoding="utf-8",
                errors="ignore"
            )

            original = text

            for old, new in REPLACEMENTS.items():

                text = text.replace(
                    old,
                    new
                )

            if text != original:

                file.write_text(
                    text,
                    encoding="utf-8"
                )

                fixes.append(str(file))

        except:
            pass

    return fixes