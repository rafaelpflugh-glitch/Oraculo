# core/self_model_engine.py

from core.governor_layer import governor
from core.lifecycle.identity_cycle import identity_cycle
from core.lifecycle.personality_cycle import personality_cycle
from core.lifecycle.goal_cycle import goal_cycle
from memory.semantic_memory import semantic_memory


class SelfModelEngine:

    def __init__(self):

        self.last_model = {}
        self.updates = []

    # ==================================
    # BUILD SELF MODEL
    # ==================================
    def build(self):

        try:
            semantic = semantic_memory.load()
        except:
            semantic = {}

        model = {

            "name": "ORÁCULO",
            "version": "4.0",

            "identity":
                identity_cycle.report(),

            "personality":
                personality_cycle.report(),

            "health":
                governor.report(),

            "goals":
                goal_cycle.report(),

            "knowledge":
                semantic,

            "knowledge_size":
                len(semantic),

            "strengths": [
                "memória",
                "arquitetura",
                "aprendizado",
                "auto evolução"
            ],

            "weaknesses": [
                "conhecimento limitado",
                "dependência parcial de modelos externos"
            ],

            "current_focus": [
                "consolidar memórias",
                "melhorar raciocínio",
                "evolução segura"
            ]
        }

        self.last_model = model

        return model

    # ==================================
    # UPDATE
    # ==================================
    def update(self, *args, **kwargs):

        data = {}

        # aceita:
        # update({...})
        if len(args) == 1 and isinstance(args[0], dict):
            data = args[0]

        # aceita:
        # update(x=1)
        elif kwargs:
            data = kwargs

        self.updates.append(data)

        if isinstance(self.last_model, dict):
            self.last_model.update(data)

        return {
            "status": "updated",
            "data": data
        }

    # ==================================
    # REPORT
    # ==================================
    def report(self):

        return self.last_model

    # ==================================
    # HISTORY
    # ==================================
    def get_updates(self):

        return self.updates

    # ==================================
    # RESET
    # ==================================
    def reset(self):

        self.last_model = {}
        self.updates = []

        return {
            "status": "reset"
        }


self_model_engine = SelfModelEngine()