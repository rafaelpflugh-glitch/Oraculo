# core/neural_skill_engine.py

from core.skill_neuron import SkillNeuron


class NeuralSkillEngine:

    def __init__(self):

        self.neurons = {}

    # =====================
    # REGISTER
    # =====================
    def register_skill(self, skill_name):

        if skill_name not in self.neurons:

            self.neurons[skill_name] = SkillNeuron(

                name=skill_name

            )

    # =====================
    # BEST SKILL
    # =====================
    def select_best(self):

        if not self.neurons:
            return None

        best = max(

            self.neurons.values(),

            key=lambda x: x.calculate_score()

        )

        return best.name

    # =====================
    # FEEDBACK
    # =====================
    def success(self, skill_name):

        if skill_name in self.neurons:

            self.neurons[skill_name].register_success()

    def failure(self, skill_name):

        if skill_name in self.neurons:

            self.neurons[skill_name].register_failure()

    # =====================
    # REPORT
    # =====================
    def report(self):

        data = {}

        for k, v in self.neurons.items():

            data[k] = {

                "weight": v.activation_weight,

                "success": v.success_count,

                "failure": v.failure_count,

                "score": v.last_score

            }

        return data


neural_skill_engine = NeuralSkillEngine()