# core/skill_router.py


class SkillRouter:

    def __init__(self):

        self.routes = {

            "memory_query_projects": "filesystem",
            "memory_query_preferences": "show_preferences",
            "memory_summary": "memory_summary",

            "system_status": "system_status",

            "agent_identity": "identity",

            "filesystem": "filesystem",
            "list_files": "filesystem",

            "status": "system_status"
        }

    def select(self, intent):

        if isinstance(intent, dict):
            intent_name = intent.get(
                "intent",
                "unknown"
            )
        else:
            intent_name = str(intent)

        return self.routes.get(intent_name)


skill_router = SkillRouter()