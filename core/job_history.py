import json
import os


HISTORY_FILE = r"C:\ORACULO\data\jobs\finished_jobs.json"


def save_finished_job(job):

    if os.path.exists(HISTORY_FILE):

        with open(

            HISTORY_FILE,

            "r",

            encoding="utf-8"

        ) as f:

            jobs = json.load(f)

    else:

        jobs = []

    jobs.append(

        job.to_dict()

    )

    with open(

        HISTORY_FILE,

        "w",

        encoding="utf-8"

    ) as f:

        json.dump(

            jobs,

            f,

            indent=4,

            ensure_ascii=False

        )


def get_finished_jobs():

    if not os.path.exists(HISTORY_FILE):

        return []

    with open(

        HISTORY_FILE,

        "r",

        encoding="utf-8"

    ) as f:

        return json.load(f)
