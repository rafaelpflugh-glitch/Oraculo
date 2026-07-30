# core/skill_neuron.py

from dataclasses import dataclass


@dataclass
class SkillNeuron:

    name: str

    activation_weight: float = 1.0

    usage_count: int = 0

    success_count: int = 0

    failure_count: int = 0

    last_score: float = 0.0

    # =====================
    # SCORE
    # =====================
    def calculate_score(self):

        experience = self.success_count - self.failure_count

        score = (
            self.activation_weight
            + (experience * 0.1)
        )

        self.last_score = score

        return score

    # =====================
    # SUCCESS
    # =====================
    def register_success(self):

        self.usage_count += 1

        self.success_count += 1

        self.activation_weight += 0.05

    # =====================
    # FAILURE
    # =====================
    def register_failure(self):

        self.usage_count += 1

        self.failure_count += 1

        self.activation_weight -= 0.02

        if self.activation_weight < 0.1:
            self.activation_weight = 0.1