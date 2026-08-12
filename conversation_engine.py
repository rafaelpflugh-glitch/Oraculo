# =====================================================
# ORÁCULO
# Conversation Engine
# Decide se a entrada é conversa ou tarefa
# =====================================================

from dataclasses import dataclass


@dataclass
class ConversationDecision:

    mode: str
    confidence: float
    reason: str


class ConversationEngine:

    SMALL_TALK = [

        "oi",
        "olá",
        "ola",
        "bom dia",
        "boa tarde",
        "boa noite",
        "tudo bem",
        "beleza",
        "como vai",
        "kkkk",
        "kk",
        "rs",
        "obrigado",
        "valeu"

    ]

    TASK_WORDS = [

        "crie",
        "faça",
        "faca",
        "execute",
        "analise",
        "projeto",
        "codigo",
        "código",
        "debug",
        "conserte",
        "escreva",
        "planeje",
        "pesquise"

    ]

    def classify(self, text: str):

        msg = text.lower().strip()

        if any(word in msg for word in self.SMALL_TALK):

            return ConversationDecision(

                mode="conversation",
                confidence=0.95,
                reason="small_talk"

            )

        if any(word in msg for word in self.TASK_WORDS):

            return ConversationDecision(

                mode="task",
                confidence=0.95,
                reason="explicit_task"

            )

        if len(msg.split()) <= 4:

            return ConversationDecision(

                mode="conversation",
                confidence=0.70,
                reason="short_message"

            )

        return ConversationDecision(

            mode="task",
            confidence=0.60,
            reason="default"

        )


conversation_engine = ConversationEngine()