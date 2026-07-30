from core.skill_designer import design_skill
from core.hermes_builder import build_from_proposal
from core.skill_registry import build_skill_registry


# =========================
# SKILL LIFECYCLE ENGINE
# MAGUS TECHNOMANCER CORE
# =========================
class SkillLifecycleEngine:

    def __init__(self):

        self.last_skill = None


    # =========================
    # REQUEST SKILL CREATION
    # =========================
    def request_skill(self, request: str):

        proposal = design_skill(

            request

        )

        self.last_skill = proposal

        return proposal


    # =========================
    # BUILD SKILL
    # =========================
    def build_skill(self):

        if not self.last_skill:

            return {

                "status": "error",

                "message": "no skill to build"

            }

        result = build_from_proposal(

            self.last_skill

        )

        # atualiza registry após criação
        try:

            build_skill_registry()

        except Exception as e:

            return {

                "status": "built_but_registry_failed",

                "error": str(e)

            }

        return result


    # =========================
    # FULL PIPELINE (IDEIA → SKILL REAL)
    # =========================
    def create_skill(self, request: str):

        self.request_skill(request)

        return self.build_skill()


# =========================
# SINGLETON
# =========================
skill_engine = SkillLifecycleEngine()
