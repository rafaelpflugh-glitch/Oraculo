# brain.py agora vira apenas compatibilidade

from core.router import route_request

def get_response(user_message):
    return route_request(user_message)
