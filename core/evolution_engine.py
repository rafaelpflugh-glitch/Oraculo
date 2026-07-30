from core.decision_trace import load_traces
from core.memory_intelligence import store_memory


# =========================
# EVOLUTION ENGINE
# =========================
class EvolutionEngine:

    def __init__(self):

        self.history = []


    # =========================
    # ANALYZE SYSTEM BEHAVIOR
    # =========================
    def analyze(self):

        traces = load_traces()

        errors = [

            t for t in traces

            if "ERROR" in str(t.get("result", ""))

        ]

        success = [

            t for t in traces

            if "ERROR" not in str(t.get("result", ""))

        ]

        return {

            "total": len(traces),
            "errors": len(errors),
            "success": len(success)

        }


    # =========================
    # SUGGEST IMPROVEMENTS
    # =========================
    def suggest(self, analysis):

        suggestions = []

        if analysis["errors"] > 0:

            suggestions.append("reduzir falhas em skills")

        if analysis["success"] < analysis["total"]:

            suggestions.append("melhorar routing de LLM")

        if analysis["total"] == 0:

            suggestions.append("iniciar coleta de traces")

        return suggestions


    # =========================
    # APPLY EVOLUTION
    # =========================
    def evolve(self):

        analysis = self.analyze()

        suggestions = self.suggest(analysis)

        store_memory(

            "evolution_cycle",

            {

                "analysis": analysis,

                "suggestions": suggestions

            },

            tags=["evolution"]

        )

        return {

            "analysis": analysis,

            "suggestions": suggestions

        }


# =========================
# RUN EVOLUTION CYCLE
# =========================
def run_evolution_cycle():

    engine = EvolutionEngine()

    return engine.evolve()
