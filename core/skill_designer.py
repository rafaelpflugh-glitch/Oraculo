import json
from pathlib import Path


# =========================
# DATABASE
# =========================
PROPOSAL_FILE = Path(

    "data/skills/skill_proposals.json"

)


# =========================
# SAVE PROPOSAL
# =========================
def save_proposal(skill_data):

    proposals = []

    if PROPOSAL_FILE.exists():

        try:

            proposals = json.loads(

                PROPOSAL_FILE.read_text(

                    encoding="utf-8"

                )

            )

        except:

            proposals = []

    proposals.append(

        skill_data

    )

    PROPOSAL_FILE.write_text(

        json.dumps(

            proposals,

            indent=2,

            ensure_ascii=False

        ),

        encoding="utf-8"

    )


# =========================
# DESIGN SKILL
# =========================
def design_skill(request: str):

    text = request.lower()

    skill_name = (

        text

        .replace(" ", "_")

        .replace("-", "_")

        .replace(".", "")

    )

    skill_name = (

        skill_name[:30]

        + "_skill"

    )


    skill_data = {

        "name": skill_name,

        "description": request,

        "files": [

            f"skills/{skill_name}.py"

        ],

        "dependencies": [],

        "functions": [

            "run"

        ]

    }

    save_proposal(

        skill_data

    )

    return skill_data


# =========================
# LIST PROPOSALS
# =========================
def list_skill_proposals():

    if not PROPOSAL_FILE.exists():

        return []

    try:

        return json.loads(

            PROPOSAL_FILE.read_text(

                encoding="utf-8"

            )

        )

    except:

        return []
