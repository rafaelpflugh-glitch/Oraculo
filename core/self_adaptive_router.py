from core.adaptive_router import route_skill


def adaptive_route(user_message, registry=None):
    """
    Camada de compatibilidade do ORÁCULO Genesis.

    Mantém o nome antigo adaptive_route()
    enquanto utiliza a implementação nova route_skill().
    """
    return route_skill(user_message, registry)