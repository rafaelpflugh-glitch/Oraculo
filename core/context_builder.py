# =====================================================
# ORÁCULO
# Context Builder
# Monta o estado mental antes da inferência
# =====================================================

from datetime import datetime
from pathlib import Path


class ContextBuilder:

    def __init__(self):

        # =========================
        # PERSONALIDADE
        # =========================
        try:
            self.personality = Path(
                "prompts/oraculo_personality.txt"
            ).read_text(
                encoding="utf-8"
            )
        except Exception:
            self.personality = ""

        # =========================
        # MEMÓRIA
        # =========================
        self.memory = ""

        # =========================
        # IDENTIDADE
        # =========================
        self.identity = ""

        # =========================
        # ESTADO DO SISTEMA
        # =========================
        self.system_state = ""

    # =====================================================
    # Atualizações
    # =====================================================

    def set_memory(self, memory: str):
        self.memory = memory or ""

    def set_identity(self, identity: str):
        self.identity = identity or ""

    def set_system_state(self, state: str):
        self.system_state = state or ""

    # =====================================================
    # Build Final Prompt
    # =====================================================

    def build(self, user_message: str):

        sections = [

            "=== IDENTIDADE ===",
            self.identity,

            "",

            "=== PERSONALIDADE ===",
            self.personality,

            "",

            "=== MEMÓRIA ===",
            self.memory,

            "",

            "=== ESTADO DO SISTEMA ===",
            self.system_state,

            "",

            "=== DATA ===",
            datetime.now().strftime("%d/%m/%Y %H:%M:%S"),

            "",

            "=== USUÁRIO ===",
            user_message

        ]

        return "\n".join(
            str(item)
            for item in sections
            if item is not None
        )


# =====================================================
# Singleton Global
# =====================================================

context_builder = ContextBuilder()