from abc import ABC, abstractmethod


class SkillContract(ABC):

    # nome da skill
    name: str = "unnamed"

    # tags para routing/intents
    tags: list = []

    # =========================
    # EXECUÇÃO OBRIGATÓRIA
    # =========================
    @abstractmethod
    def execute(self, user_message: str):
        """
        Toda skill precisa implementar isso.
        """
        pass

    # =========================
    # METADADOS
    # =========================
    def skill_definition(self):

        return {

            "name": self.name,

            "tags": self.tags,

            "description": "Skill padrão ORÁCULO"

        }
