import subprocess


def run():

    result = subprocess.run(

        [

            "python",

            "-m",

            "pip",

            "check"

        ],

        capture_output=True,

        text=True

    )

    return result.stdout