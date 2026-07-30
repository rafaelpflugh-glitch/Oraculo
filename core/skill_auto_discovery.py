# core/skill_auto_discovery.py

import json
from typing import Dict, Any

from core.skill_engine import skill_engine
from memory.memory_engine import memory_engine


# ==================================
# SKILL AUTO DISCOVERY ENGINE
# ==================================
class SkillAutoDiscovery:

    def __init__(self):

        self.discovery_log = []

    # ==================================
    # ANALYZE PATTERNS
    # ==================================
    def analyze(self, data: Dict[str, Any]):

        patterns = data.get("patterns", [])

        for p in patterns:

            if self._is_new_skill_candidate(p):

                self._propose_skill(p)

    # ==================================
    # DETECT SKILL CANDIDATE
    # ==================================
    def _is_new_skill_candidate(self, pattern: Dict[str, Any]) -> bool:

        frequency = pattern.get("frequency", 0)

        success_related_tasks = pattern.get("success_cases", 0)

        return frequency > 5 and success_related_tasks > 3

    # ==================================
    # PROPOSE NEW SKILL
    # ==================================
    def _propose_skill(self, pattern: Dict[str, Any]):

        name = f"auto_skill_{pattern['name']}"

        logic = self._generate_logic(pattern)

        skill_engine.create_skill(

            name=name,

            logic=logic

        )

        self.discovery_log.append({

            "skill": name,

            "pattern": pattern

        })

    # ==================================
    # GENERATE LOGIC (SIMULADO EVOLUTIVO)
    # ==================================
    def _generate_logic(self, pattern):

        def dynamic_skill(input_data):

            return {

                "pattern_applied": pattern,

                "input": input_data,

                "status": "auto_generated_skill_executed"

            }

        return dynamic_skill


# ==================================
# SINGLETON
# ==================================
skill_auto_discovery = SkillAutoDiscovery()