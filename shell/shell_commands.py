from core.service_controller import controller
from core.goal_manager import list_goals
from core.decision_trace import explain_last_decision


def cmd_status():

    return controller.status()


def cmd_goals():

    return list_goals()


def cmd_trace():

    return explain_last_decision()


def cmd_memory():

    return {

        "status": "future",

        "message": "memory browser ainda não implementado"

    }


def cmd_help():

    return [

        "on",

        "off",

        "pause",

        "game",

        "status",

        "goals",

        "trace",

        "memory",

        "help",

        "exit"

    ]
