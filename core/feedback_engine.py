from memory.agent.memory_store import load_memory, save_memory
from time import time


# =========================
# REGISTRO DE FEEDBACK
# =========================
def register_feedback(task_name: str, result: str, success: bool):

    memory = load_memory()

    feedback_log = memory.get("feedback", [])

    entry = {

        "task": task_name,

        "result": str(result),

        "success": success,

        "timestamp": time()

    }

    feedback_log.append(entry)

    memory["feedback"] = feedback_log

    save_memory(memory)

    return entry


# =========================
# SCORE DE PERFORMANCE DO SKILL
# =========================
def get_skill_score(skill_name: str):

    memory = load_memory()

    feedback_log = memory.get("feedback", [])

    relevant = [

        f for f in feedback_log

        if f["task"] == skill_name

    ]

    if not relevant:

        return 0.5  # neutro inicial

    success_count = sum(1 for f in relevant if f["success"])

    return success_count / len(relevant)


def get_all_feedback():
    return []
