# =========================
# 🧠 ORÁCULO BRAIN DASHBOARD
# VISUALIZAÇÃO EM TEMPO REAL DO RACIOCÍNIO
# =========================

import time
from core.event_bus import get_events
from memory.agent.memory_weight import get_important
from memory.agent.learning.learning_core import get_learning_report
from core.fast_router import fast_route
from core.response_cache import get_cached_response


# =========================
# SNAPSHOT DO CÉREBRO
# =========================
def get_brain_snapshot(user_message=None):

    snapshot = {
        "timestamp": time.time(),

        # 🔥 memória ativa
        "important_memory": get_important(5),

        # 🧠 aprendizado
        "learning": get_learning_report(),

        # ⚡ performance
        "cache_hit": bool(user_message and get_cached_response(user_message)),
        "fast_path": bool(user_message and fast_route(user_message)),

        # ⚡ eventos do sistema
        "recent_events": dict(get_events()) if get_events() else {}
    }

    return snapshot


# =========================
# DASHBOARD VISUAL (CLI)
# =========================
def render_dashboard(user_message=None):

    data = get_brain_snapshot(user_message)

    print("\n" + "="*60)
    print("🧠 ORÁCULO BRAIN DASHBOARD")
    print("="*60)

    print("\n⚡ PERFORMANCE")
    print("Cache:", data["cache_hit"])
    print("Fast:", data["fast_path"])

    print("\n🧠 MEMORY WEIGHT")
    for k, v in data["important_memory"]:
        print(f"- {k} | weight={v['weight']:.2f}")

    print("\n📊 LEARNING")
    print("Patterns:", data["learning"]["pattern_count"])
    print("Suggestions:", len(data["learning"]["suggestions"]))

    print("\n⚡ EVENTS")
    print("Event types:", len(data["recent_events"]))

    print("\n" + "="*60)
