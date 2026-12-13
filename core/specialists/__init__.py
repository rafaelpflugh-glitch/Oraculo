# -*- coding: utf-8 -*-
"""
Auto-descoberta e roteamento dos Agentes Especialistas em `core/specialists/`.
Qualquer novo arquivo `*_agent.py` colocado nesta pasta com um objeto `AGENT` é carregado automaticamente.
"""

import importlib
import os
from typing import Optional

from core.specialists.base import SpecialistAgent

_SPECIALISTS_CACHE: dict[str, SpecialistAgent] = {}


def load_specialists(force_reload: bool = False) -> dict[str, SpecialistAgent]:
    global _SPECIALISTS_CACHE
    if _SPECIALISTS_CACHE and not force_reload:
        return _SPECIALISTS_CACHE

    loaded: dict[str, SpecialistAgent] = {}
    folder = os.path.dirname(__file__)
    for fname in sorted(os.listdir(folder)):
        if fname.endswith("_agent.py") and not fname.startswith("__"):
            mod_name = f"core.specialists.{fname[:-3]}"
            try:
                mod = importlib.import_module(mod_name)
                if force_reload:
                    mod = importlib.reload(mod)
                agent = getattr(mod, "AGENT", None)
                if isinstance(agent, SpecialistAgent):
                    loaded[agent.id] = agent
            except Exception as e:
                print(f"[AVISO SPECIALIST LOADER] Falha ao carregar {fname}: {e}")

    _SPECIALISTS_CACHE = loaded
    return loaded


def list_specialists() -> list[SpecialistAgent]:
    return list(load_specialists().values())


def route_to_specialist(user_input: str) -> Optional[SpecialistAgent]:
    """
    Seleciona o especialista com maior pontuação de aderência ao pedido.
    Suporta invocação direta (@sysadmin, @cyber, @coder, @pesquisador) ou detecção automática.
    """
    specialists = load_specialists()
    if not specialists:
        return None

    text_lower = (user_input or "").lower().strip()
    best_agent = None
    best_score = 0

    for agent in specialists.values():
        sc = agent.match_score(text_lower)
        if sc > best_score:
            best_score = sc
            best_agent = agent

    if best_agent and best_score > 0:
        return best_agent

    # Fallback padrão para tarefas gerais: coder (com foco em execução limpa)
    return specialists.get("coder") or next(iter(specialists.values()))
