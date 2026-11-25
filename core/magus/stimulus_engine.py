# ==========================================
# MAGUS STIMULUS ENGINE
# MAGUS V0.2
# ==========================================

from datetime import datetime


class StimulusEngine:

    def process(
        self,
        content: str,
        source: str = "user",
        priority: int = 5
    ):

        content = str(content or "").strip()

        priority = max(
            1,
            min(10, int(priority))
        )

        characteristics = []

        text = content.lower()

        if not content:
            characteristics.append("empty")

        if "?" in content:
            characteristics.append("question")

        if any(
            word in text
            for word in [
                "erro",
                "falha",
                "problema",
                "bug",
                "exception"
            ]
        ):
            characteristics.append("problem")

        if any(
            word in text
            for word in [
                "projeto",
                "sistema",
                "oraculo",
                "magus",
                "hermes"
            ]
        ):
            characteristics.append("project_related")

        if any(
            word in text
            for word in [
                "urgente",
                "agora",
                "importante",
                "preciso"
            ]
        ):
            characteristics.append("high_relevance")

        if any(
            word in text
            for word in [
                "aprenda",
                "aprender",
                "melhore",
                "evolua",
                "estude"
            ]
        ):
            characteristics.append("learning")

        return {

            "timestamp": datetime.now().isoformat(),

            "source": source,

            "content": content,

            "priority": priority,

            "characteristics": characteristics,

            "has_question": "question" in characteristics,

            "has_problem": "problem" in characteristics,

            "project_related": (
                "project_related"
                in characteristics
            ),

            "learning_related": (
                "learning"
                in characteristics
            )

        }


stimulus_engine = StimulusEngine()