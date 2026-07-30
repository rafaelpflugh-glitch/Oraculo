# core/skill_engine.py

from typing import Dict, Any, List, Optional

from memory.memory_engine import memory_engine


def get_governor():
    from core.governor_layer import governor
    return governor


# ==================================
# SKILL ENGINE (MAGUS VERSION)
# ==================================
class SkillEngine:

    def __init__(self):

        self.skills = {}

        self.skill_scores = {}

        self.execution_log = []

    # ==================================
    # REGISTER SKILL
    # ==================================
    def register_skill(
        self,
        name: str,
        skill: Any,
        base_score: float = 0.5
    ):

        self.skills[name] = skill

        self.skill_scores[name] = base_score

    # ==================================
    # SELECT BEST SKILL
    # ==================================
    def select_skill(
        self,
        intent: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Optional[Any]:

        best_skill = None

        best_score = -1.0

        for name, skill in self.skills.items():

            score = self._score_skill(
                name,
                intent,
                context
            )

            if score > best_score:

                best_score = score

                best_skill = skill

        return best_skill

    # ==================================
    # SKILL SCORING ENGINE
    # ==================================
    def _score_skill(
        self,
        name: str,
        intent: Dict[str, Any],
        context: Dict[str, Any]
    ) -> float:

        base = self.skill_scores.get(name, 0.5)

        history = memory_engine.get_skill_history(name)

        success_rate = history.get("success_rate", 1.0)

        relevance = 0.0

        if intent.get("skill_hint") == name:

            relevance = 0.7

        return base + success_rate * 0.3 + relevance

    # ==================================
    # RUN SKILL
    # ==================================
    def run(
        self,
        skill_name: str,
        input_data: Dict[str, Any]
    ) -> Any:

        skill = self.skills.get(skill_name)

        if not skill:

            return {
                "error": "skill_not_found"
            }

        try:

            result = skill.execute(input_data)

            self._update_success(skill_name, True)

            return result

        except Exception as e:

            self._update_success(skill_name, False)

            return {
                "error": str(e)
            }

    # ==================================
    # AUTO SKILL CREATION (MAGUS FEATURE)
    # ==================================
    def create_skill(
        self,
        name: str,
        logic: Any
    ):

        self.skills[name] = logic

        self.skill_scores[name] = 0.5

        memory_engine.store_skill(

            name=name,

            metadata={
                "auto_created": True
            }

        )

    # ==================================
    # UPDATE PERFORMANCE
    # ==================================
    def _update_success(
        self,
        name: str,
        success: bool
    ):

        history = memory_engine.get_skill_history(name)

        total = history.get("total", 0) + 1

        success_count = history.get("success", 0)

        if success:

            success_count += 1

        memory_engine.update_skill_history(

            name,

            {

                "total": total,

                "success": success_count,

                "success_rate": success_count / total

            }

        )


# ==================================
# SINGLETON
# ==================================
skill_engine = SkillEngine()