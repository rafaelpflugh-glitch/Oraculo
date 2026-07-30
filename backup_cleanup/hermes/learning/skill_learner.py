import json
import os

from hermes.learning.pattern_detector import detect_pattern


FILE = "hermes/learning/skill_memory.json"


# =========================
# LOAD
# =========================
def load_memory():

    if not os.path.exists(FILE):

        return {
            "patterns": [],
            "learned_skills": []
        }

    with open(FILE, "r", encoding="utf-8") as f:

        return json.load(f)


# =========================
# SAVE
# =========================
def save_memory(data):

    with open(FILE, "w", encoding="utf-8") as f:

        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )


# =========================
# 🧠 LEARNING ENGINE
# =========================
def learn_from_interaction(user_message):

    memory = load_memory()

    pattern = detect_pattern(user_message)

    if not pattern:
        return

    memory["patterns"].append(pattern)

    # evita duplicatas
    existing = [
        x["skill"]
        for x in memory["learned_skills"]
    ]

    if pattern["skill"] not in existing:

        memory["learned_skills"].append({

            "skill": pattern["skill"],
            "category": pattern["category"],
            "usage_count": 1
        })

    else:

        for skill in memory["learned_skills"]:

            if skill["skill"] == pattern["skill"]:

                skill["usage_count"] += 1

    save_memory(memory)
