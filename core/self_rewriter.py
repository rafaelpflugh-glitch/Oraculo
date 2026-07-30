import os
from datetime import datetime

from core.self_observer import self_observer
from core.meta_adaptive_engine import meta_engine


# =========================
# SELF REWRITER ENGINE
# ORÁCULO EVOLUTION CORE
# =========================
class SelfRewriter:

    def __init__(self):

        self.suggestions = []


    # =========================
    # ANALISA SISTEMA COMPLETO
    # =========================
    def analyze(self):

        obs = self_observer.report()

        meta = meta_engine.report()

        return {

            "observer": obs,

            "meta": meta

        }


    # =========================
    # GERA SUGESTÕES DE REWRITE
    # =========================
    def generate_rewrite_suggestions(self):

        analysis = self.analyze()

        suggestions = []


        # =========================
        # DETECÇÃO DE INSTABILIDADE
        # =========================
        if analysis["observer"]["status"] == "DEGRADED":

            suggestions.append({

                "type": "stability_fix",

                "action": "Refatorar decision_engine e provider_router",

                "priority": "HIGH"

            })


        # =========================
        # OTIMIZAÇÃO DE PERFORMANCE
        # =========================
        if "Sistema estável" in str(analysis["meta"]):

            suggestions.append({

                "type": "optimization",

                "action": "Reduzir tamanho de prompts do THINK ENGINE",

                "priority": "MEDIUM"

            })


        # =========================
        # MELHORIA DE ARQUITETURA
        # =========================
        suggestions.append({

            "type": "architecture",

            "action": "Centralizar decisão de provider no META ENGINE",

            "priority": "LOW"

        })


        self.suggestions = suggestions

        return suggestions


    # =========================
    # GERADOR DE PATCH (SEGURO)
    # =========================
    def generate_patch(self):

        suggestions = self.generate_rewrite_suggestions()

        timestamp = datetime.now().isoformat()


        patch = f"""
# =========================
# ORÁCULO AUTO PATCH
# GENERATED: {timestamp}
# =========================

"""

        for s in suggestions:

            patch += f"""
# TYPE: {s['type']}
# PRIORITY: {s['priority']}
# ACTION: {s['action']}

"""

        return patch


    # =========================
    # EXPORTA RELATÓRIO
    # =========================
    def export_report(self):

        report = self.generate_patch()

        path = "data/evolution/auto_patch.txt"

        os.makedirs(os.path.dirname(path), exist_ok=True)

        with open(path, "w", encoding="utf-8") as f:

            f.write(report)

        return path


# =========================
# SINGLETON
# =========================
self_rewriter = SelfRewriter()
