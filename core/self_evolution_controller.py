# core/self_evolution_controller.py

import json
from datetime import datetime
from pathlib import Path

from core.self_rewriter import self_rewriter
from core.governor_layer import governor


EVOLUTION_LOG = Path(
    "data/evolution/evolution_log.json"
)


class SelfEvolutionController:

    def __init__(self):

        self.pending_changes = []

        self.applied_changes = []

    # =========================
    # 1. GERAR PROPOSTAS
    # =========================
    def generate(self):

        suggestions = (
            self_rewriter.generate_rewrite_suggestions()
        )

        self.pending_changes = suggestions

        return suggestions

    # =========================
    # 2. VALIDAR MUDANÇA
    # =========================
    def validate(self, suggestion):

        decision = governor.validate_evolution(
            suggestion
        )

        return decision["allowed"]

    # =========================
    # 3. APLICAR MUDANÇA
    # =========================
    def apply(self, suggestion):

        decision = governor.validate_evolution(
            suggestion
        )

        if not decision["allowed"]:

            return False

        change = {

            "timestamp":
                datetime.now().isoformat(),

            "suggestion":
                suggestion,

            "status":
                "applied",

            "reason":
                decision["reason"]

        }

        self.applied_changes.append(
            change
        )

        self.log(
            change
        )

        return True

    # =========================
    # 4. LOG DE EVOLUÇÃO
    # =========================
    def log(self, change):

        EVOLUTION_LOG.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        try:

            data = []

            if EVOLUTION_LOG.exists():

                try:

                    data = json.loads(

                        EVOLUTION_LOG.read_text(
                            encoding="utf-8"
                        )

                    )

                except Exception:

                    data = []

            data.append(
                change
            )

            EVOLUTION_LOG.write_text(

                json.dumps(
                    data,
                    indent=2,
                    ensure_ascii=False
                ),

                encoding="utf-8"

            )

        except Exception as e:

            print(

                f"[EVOLUTION LOG ERROR] {e}"

            )

    # =========================
    # 5. CICLO DE EVOLUÇÃO
    # =========================
    def cycle(self):

        suggestions = self.generate()

        applied = []

        for suggestion in suggestions:

            if self.apply(
                suggestion
            ):

                applied.append(
                    suggestion
                )

        return {

            "generated":
                len(suggestions),

            "applied":
                len(applied),

            "pending":
                len(suggestions) - len(applied),

            "changes":
                applied

        }


# =========================
# SINGLETON
# =========================
self_evolution_controller = (
    SelfEvolutionController()
)