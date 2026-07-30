# =========================
# PLAN PARSER
# =========================
def parse_plan(plan_text):

    tasks = []

    for line in plan_text.splitlines():

        line = line.strip()

        if not line:

            continue

        # remove numeração
        if "." in line:

            first, rest = line.split(

                ".",

                maxsplit=1

            )

            if first.strip().isdigit():

                line = rest.strip()

        tasks.append(

            line

        )

    return tasks
