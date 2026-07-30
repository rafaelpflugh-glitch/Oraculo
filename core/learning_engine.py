from collections import defaultdict
from core.conversation_memory import load_history
from core.skill_lifecycle import skill_engine


# =========================
# AUTO LEARNING ENGINE
# MAGUS EVOLUTION CORE
# =========================
class LearningEngine:

    def __init__(self):

        self.patterns = defaultdict(int)


    # =========================
    # ANALISA HISTÓRICO
    # =========================
    def analyze(self):

        history = load_history()

        for entry in history:

            text = entry.get("user", "").lower()

            self.patterns[text] += 1

        return self.patterns


    # =========================
    # DETECTA REPETIÇÃO
    # =========================
    def detect_repetition(self, threshold=3):

        repeated = []

        for text, count in self.patterns.items():

            if count >= threshold:

                repeated.append((text, count))

        return repeated


    # =========================
    # SUGERE SKILLS AUTOMATICAMENTE
    # =========================
    def suggest_skills(self):

        repeated = self.detect_repetition()

        suggestions = []

        for text, count in repeated:

            suggestion = {

                "text": text,

                "count": count,

                "suggestion": "Criar skill para automatizar este padrão?"

            }

            suggestions.append(suggestion)

        return suggestions


    # =========================
    # AUTO EVOLUÇÃO (HOOK FUTURO)
    # =========================
    def evolve(self):

        suggestions = self.suggest_skills()

        if suggestions:

            print("\n[ORÁCULO EVOLUTION DETECTED]")

            for s in suggestions:

                print(s)


# =========================
# SINGLETON
# =========================
learning_engine = LearningEngine()
