# ==========================================
# MAGUS CORE
# MAGUS V0.2
# ==========================================

from core.magus.stimulus_engine import (
    stimulus_engine
)

from core.magus.emotion_engine import (
    emotion_engine
)

from core.magus.reflection_engine import (
    reflection_engine
)

from core.magus.decision_engine import (
    decision_engine
)

from core.magus.action_engine import (
    action_engine
)


class MagusCore:

    def think(
        self,
        content: str,
        source: str = "user",
        priority: int = 5
    ):

        # =====================================
        # 1. ESTÍMULO
        # =====================================

        stimulus = stimulus_engine.process(

            content=content,

            source=source,

            priority=priority

        )

        # =====================================
        # 2. ESTADO EMOCIONAL
        # =====================================

        emotion = emotion_engine.process(

            stimulus

        )

        # =====================================
        # 3. REFLEXÃO
        # =====================================

        reflection = reflection_engine.process(

            stimulus,

            emotion

        )

        # =====================================
        # 4. DECISÃO
        # =====================================

        decision = decision_engine.process(

            reflection

        )

        # =====================================
        # 5. AÇÃO PROPOSTA
        # =====================================

        action = action_engine.process(

            decision,

            reflection

        )

        # =====================================
        # RESULTADO COGNITIVO
        # =====================================

        return {

            "stimulus": stimulus,

            "emotion": emotion,

            "reflection": reflection,

            "decision": decision,

            "action": action

        }


magus_core = MagusCore()