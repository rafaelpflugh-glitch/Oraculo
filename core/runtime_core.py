import time
from core.agent_core import run_agent
from core.supervisor_layer import supervise_system
from core.memory_intelligence import store_memory
from core.tool_ecosystem import execute_tool
from core.self_improvement_loop import run_self_improvement_cycle


# =========================
# ORÁCULO RUNTIME CORE
# =========================
class OraculoRuntime:

    def __init__(self):

        self.running = True
        self.event_queue = []


    # =========================
    # EVENT INPUT
    # =========================
    def add_event(self, event: str):

        self.event_queue.append(event)


    # =========================
    # PROCESS SINGLE EVENT
    # =========================
    def process_event(self, event: str):

        # 1. AGENTE PRINCIPAL
        agent_output = run_agent(event)

        # 2. SELF IMPROVEMENT LOOP
        improved = run_self_improvement_cycle(event)

        # 3. SUPERVISÃO GLOBAL
        supervision = supervise_system(event, improved.get("results", []))

        # 4. MEMÓRIA
        store_memory(event, agent_output.get("results", []), tags=["runtime"])

        return {

            "event": event,
            "agent": agent_output,
            "improvement": improved,
            "supervision": supervision

        }


    # =========================
    # MAIN LOOP (SISTEMA VIVO)
    # =========================
    def run(self):

        print("[ORACULO RUNTIME] iniciado...")

        while self.running:

            if self.event_queue:

                event = self.event_queue.pop(0)

                print(f"[ORACULO] processando: {event}")

                result = self.process_event(event)

                print("[ORACULO RESULT]", result)

            else:

                # idle inteligente
                time.sleep(0.5)


# =========================
# START RUNTIME
# =========================
def start_runtime():

    runtime = OraculoRuntime()

    return runtime
