# ==========================================
# MAGUS DECISION ENGINE
# ==========================================


class DecisionEngine:

    def process(
        self,
        reflection
    ):

        importance = reflection["importance"]

        if importance >= 8:
            return "urgent"

        if importance >= 5:
            return "planned"

        return "ignore"


decision_engine = DecisionEngine()