from core.feedback_core import feedback_core


# =========================
# LEARNING ENGINE V3
# =========================
class LearningEngine:

    def report(self):

        feedback = feedback_core.report()

        return {

            "feedback": feedback,

            "state": "learning"

        }


# =========================
# SINGLETON
# =========================
learning_engine = LearningEngine()