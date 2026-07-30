import json
import sys
from skills import skill_manager


# =========================
# HERMES SKILL EXECUTOR
# =========================
def main():

    if len(sys.argv) < 3:
        print("❌ Uso: run_skill.py <skill_name> <json_payload>")
        return

    skill_name = sys.argv[1]

    try:
        payload = json.loads(sys.argv[2])
    except Exception as e:
        print(f"❌ JSON inválido: {e}")
        return

    # =========================
    # EXECUTA SKILL
    # =========================
    result = skill_manager.execute(skill_name, payload)

    print(json.dumps({
        "skill": skill_name,
        "result": result
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
