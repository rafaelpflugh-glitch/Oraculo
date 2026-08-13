import time

from core.router import route_request


# =====================================================
# ORÁCULO RUNTIME CORE
#
# Responsabilidade:
# - receber mensagens
# - encaminhar para o router
# - devolver respostas
# - controlar o ciclo principal do runtime
#
# O runtime NÃO:
# - planeja tarefas
# - executa self-improvement
# - supervisiona cada mensagem
# - chama modelos diretamente
#
# Essas responsabilidades pertencem às camadas próprias.
# =====================================================


class OraculoRuntime:

    def __init__(self):
        self.running = True
        self.event_queue = []
        self.last_result = None

    # =================================================
    # EVENT INPUT
    # =================================================

    def add_event(self, event: str):

        if event is None:
            return

        event = str(event).strip()

        if not event:
            return

        self.event_queue.append(event)

    # =================================================
    # PROCESS SINGLE EVENT
    # =================================================

    def process_event(self, event: str):

        event = str(event or "").strip()

        if not event:
            return {
                "event": event,
                "result": {
                    "content": "",
                    "intent": "empty",
                    "source": "runtime",
                    "cached": False,
                    "metadata": {}
                }
            }

        print(f"[ORÁCULO] processando: {event}")

        try:

            result = route_request(event)

            self.last_result = {
                "event": event,
                "result": result
            }

            return self.last_result

        except Exception as error:

            print(
                f"[ORÁCULO ERROR] "
                f"{type(error).__name__}: {error}"
            )

            self.last_result = {
                "event": event,
                "result": {
                    "content": (
                        "Tive um problema ao processar isso. "
                        "Vou verificar o que aconteceu."
                    ),
                    "intent": "error",
                    "source": "runtime_error",
                    "cached": False,
                    "metadata": {},
                    "error": str(error)
                }
            }

            return self.last_result

    # =================================================
    # PROCESS QUEUE
    # =================================================

    def process_pending_events(self):

        results = []

        while self.event_queue:

            event = self.event_queue.pop(0)

            result = self.process_event(event)

            results.append(result)

        return results

    # =================================================
    # MAIN LOOP
    # =================================================

    def run(self):

        print("[ORACULO RUNTIME] iniciado...")

        while self.running:

            if self.event_queue:

                results = self.process_pending_events()

                for result in results:

                    self.display_result(result)

            else:

                time.sleep(0.1)

    # =================================================
    # DISPLAY RESULT
    # =================================================

    def display_result(self, result):

        if not result:
            return

        data = result.get("result", result)

        if not isinstance(data, dict):
            print(f"[ORÁCULO] {data}")
            return

        content = data.get("content")

        if content is None:
            content = data.get("response")

        if content is None:
            content = str(data)

        print()
        print(f"[ORÁCULO] {content}")
        print()

    # =================================================
    # STOP
    # =================================================

    def stop(self):

        self.running = False

    # =================================================
    # STATUS
    # =================================================

    def status(self):

        return {
            "running": self.running,
            "queue_size": len(self.event_queue),
            "last_result": self.last_result
        }


# =====================================================
# START RUNTIME
# =====================================================

def start_runtime():

    return OraculoRuntime()