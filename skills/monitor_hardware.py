"""
Competência de monitoramento real de hardware (CPU, RAM, Disco, GPU) do Cyberdeck.
"""
from core.cyberdeck_arsenal import get_system_health


def execute(**kwargs):
    return get_system_health(kwargs)


def run(payload=None):
    return get_system_health({})
