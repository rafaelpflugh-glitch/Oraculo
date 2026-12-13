# -*- coding: utf-8 -*-
"""
Classe base para Agentes Especialistas modulares do ORÁCULO.
Para criar um novo agente no seu ecossistema, basta criar um arquivo `*_agent.py`
nesta pasta (`core/specialists/`) contendo um objeto `AGENT = SpecialistAgent(...)`.
"""

from dataclasses import dataclass, field
from typing import Callable, Optional


@dataclass
class SpecialistAgent:
    id: str
    badge: str
    description: str
    model_role: str = "executor"  # "executor" | "auditor" | "oracle"
    triggers: list[str] = field(default_factory=list)
    allowed_tools: list[str] = field(default_factory=list)
    instructions: str = ""
    use_web_presearch: bool = False
    fast_path: Optional[Callable[[str], Optional[str]]] = None

    def match_score(self, text_lower: str) -> int:
        # Menção explícita (@sysadmin, @cyber, @coder, @pesquisador) tem prioridade absoluta
        if text_lower.startswith(f"@{self.id}") or f"@{self.id} " in text_lower:
            return 1000
        score = 0
        for trig in self.triggers:
            if trig in text_lower:
                score += 2 if " " in trig else 1
        return score
