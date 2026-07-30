from core.plugin_registry import build_registry
from core.skill_registry import build_skill_registry
from core.worker_manager import start_workers


def start_oraculo():

    print("══════════════════════════════")
    print("VERITAS OSCILLAT")
    print("SIC MAGUS TECNOMANCER")
    print("══════════════════════════════")

    print("Inicializando núcleo ORÁCULO...")

    build_registry()
    print("✓ Plugins carregados")

    build_skill_registry()
    print("✓ Skills registradas")

    start_workers()
    print("✓ Async Engine online")

    print("Observando as oscilações da realidade...")
    print("══════════════════════════════")
