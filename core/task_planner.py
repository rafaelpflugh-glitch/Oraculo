from core.goal_manager import (
    get_active_goals,
    add_subtask
)


# =========================
# PLAN GOALS
# =========================
def plan_goals():

    goals = get_active_goals()

    for goal in goals:

        title = goal["title"].lower()

        # =================================
        # TELEGRAM
        # =================================
        if "telegram" in title:

            add_subtask(

                goal["title"],

                "Criar telegram_adapter.py"

            )

            add_subtask(

                goal["title"],

                "Implementar envio de mensagens"

            )

            add_subtask(

                goal["title"],

                "Implementar recebimento de mensagens"

            )

            add_subtask(

                goal["title"],

                "Criar plugin Telegram"

            )

        # =================================
        # ESP32
        # =================================
        elif "esp32" in title:

            add_subtask(

                goal["title"],

                "Criar esp32_adapter.py"

            )

            add_subtask(

                goal["title"],

                "Implementar comunicação serial"

            )

            add_subtask(

                goal["title"],

                "Criar skill ESP32"

            )

        # =================================
        # HERMES
        # =================================
        elif "hermes" in title:

            add_subtask(

                goal["title"],

                "Criar hermes_provider"

            )

            add_subtask(

                goal["title"],

                "Integrar Ollama"

            )

            add_subtask(

                goal["title"],

                "Criar fallback de modelos"

            )
