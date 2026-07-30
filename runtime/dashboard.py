# runtime/dashboard.py

from memory.agent.observability import get_logs, get_stats


def render_dashboard():

    print("\n🧠 ORÁCULO DASHBOARD\n")

    print("📊 ESTATÍSTICAS:")

    stats = get_stats()

    for k, v in stats.items():

        print(f"- {k}: {v}")

    print("\n📜 LOGS RECENTES:\n")

    for log in get_logs():

        print(f"[{log['label']}] {log['message']}")
