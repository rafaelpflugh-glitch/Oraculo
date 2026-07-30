from core.plugin_registry import build_registry
from core.skill_registry import build_skill_registry
from core.worker_manager import start_workers

# 🔥 MEMORY LOOP (NOVA CAMADA VIVA)
from memory.agent.memory_daemon import memory_daemon
from threading import Thread


# =========================
# START ORÁCULO
# =========================
def start_oraculo():

    print()
    print("══════════════════════")
    print("VERITAS OSCILLAT")
    print("SIC MAGUS TECNOMANCER")
    print("══════════════════════")
    print()

    print("Inicializando núcleo ORÁCULO...")
    print()

    # =========================
    # PLUGINS
    # =========================
    build_registry()
    print("✓ Plugins carregados")

    # =========================
    # SKILLS
    # =========================
    build_skill_registry()
    print("✓ Skills registradas")

    # =========================
    # WORKERS (EXECUÇÃO ASSÍNCRONA)
    # =========================
    start_workers()
    print("✓ Workers online")

    # =========================
    # MEMORY DAEMON (CÉREBRO VIVO)
    # =========================
    Thread(
        target=memory_daemon,
        daemon=True
    ).start()

    print("✓ Memory Daemon online")

    print()
    print("Observando as oscilações da realidade...")
    print()
    print("══════════════════════")
