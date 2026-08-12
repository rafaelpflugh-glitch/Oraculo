from dataclasses import dataclass


# =====================================================
# DECISÃO DE CONVERSA
# =====================================================

@dataclass
class ConversationDecision:

    mode: str
    confidence: float
    reason: str


# =====================================================
# ENGINE
# =====================================================

class ConversationEngine:

    SMALL_TALK = [

        "oi",
        "olá",
        "ola",
        "bom dia",
        "boa tarde",
        "boa noite",
        "beleza",
        "tudo bem",
        "como vai",
        "kkkk",
        "kk",
        "rs",
        "valeu",
        "obrigado"

    ]

    TASK_WORDS = [

        "crie",
        "faça",
        "faca",
        "execute",
        "analise",
        "analisar",
        "pesquise",
        "debug",
        "codigo",
        "código",
        "programa",
        "projeto",
        "planeje",
        "construa"

    ]

    def classify(self, text: str):

        msg = text.lower().strip()

        # Conversa explícita
        if any(word in msg for word in self.SMALL_TALK):

            return ConversationDecision(

                mode="conversation",
                confidence=0.95,
                reason="small_talk"

            )

        # Pedido de tarefa
        if any(word in msg for word in self.TASK_WORDS):

            return ConversationDecision(

                mode="agent",
                confidence=0.95,
                reason="explicit_task"

            )

        # Mensagens muito curtas tendem a ser conversa
        if len(msg.split()) <= 4:

            return ConversationDecision(

                mode="conversation",
                confidence=0.70,
                reason="short_message"

            )

        # padrão
        return ConversationDecision(

            mode="agent",
            confidence=0.60,
            reason="default"

        )


conversation_engine = ConversationEngine()