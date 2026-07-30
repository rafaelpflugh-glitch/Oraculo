# core/llm.py

class LLM:

    def __init__(self):

        self.history = []

    # =========================
    # GENERATE RESPONSE
    # =========================
    def generate(self, prompt, context=None):

        response = f"[MAGUS LLM RESPONSE] {prompt}"

        self.history.append({

            "prompt": prompt,

            "response": response

        })

        return response

    # =========================
    # REPORT
    # =========================
    def report(self):

        return {

            "total_calls": len(self.history)

        }


# =========================
# SINGLETON (CRÍTICO)
# =========================
llm = LLM()