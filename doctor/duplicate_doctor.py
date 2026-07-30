import hashlib
from pathlib import Path
from collections import defaultdict


def run():

    hashes = defaultdict(list)

    for file in Path(".").rglob("*"):

        if not file.is_file():

            continue

        try:

            data = file.read_bytes()

            h = hashlib.md5(data).hexdigest()

            hashes[h].append(str(file))

        except:
            pass

    duplicates = []

    for group in hashes.values():

        if len(group) > 1:

            duplicates.append(group)

    return duplicates