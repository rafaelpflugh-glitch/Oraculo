# ==========================================
# MAGUS REFLECTION ENGINE
# MAGUS V0.2
# ==========================================


class ReflectionEngine:

    def process(
        self,
        stimulus,
        emotion
    ):

        priority = stimulus.get(
            "priority",
            5
        )

        characteristics = stimulus.get(
            "characteristics",
            []
        )

        reasons = []

        if "question" in characteristics:

            reasons.append(
                "O usuário está buscando informação ou compreensão."
            )

        if "problem" in characteristics:

            reasons.append(
                "Existe um possível problema que exige análise."
            )

        if "project_related" in characteristics:

            reasons.append(
                "O estímulo está relacionado a um projeto."
            )

        if "learning" in characteristics:

            reasons.append(
                "O estímulo pode representar uma oportunidade de aprendizado."
            )

        if "high_relevance" in characteristics:

            reasons.append(
                "O conteúdo contém indicadores explícitos de relevância."
            )

        if not reasons:

            reasons.append(
                "Nenhum fator especial foi identificado."
            )

        importance = priority

        if "high_relevance" in characteristics:

            importance += 1

        if "problem" in characteristics:

            importance += 1

        importance = min(
            10,
            importance
        )

        return {

            "importance": importance,

            "reasons": reasons,

            "emotion": emotion,

            "stimulus": stimulus,

            "attention_required": (
                importance >= 6
            ),

            "requires_action": (
                importance >= 8
            )

        }


reflection_engine = ReflectionEngine()