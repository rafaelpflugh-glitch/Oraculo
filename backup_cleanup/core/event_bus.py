# =========================
# ⚡ ORÁCULO EVENT BUS
# SISTEMA NERVOSO DO AGENTE
# =========================

from collections import defaultdict
import time

EVENTS = defaultdict(list)


# =========================
# EMIT EVENT
# =========================
def emit(event_type, data):

    EVENTS[event_type].append({
        "data": data,
        "timestamp": time.time()
    })


# =========================
# GET EVENTS
# =========================
def get_events(event_type=None):

    if event_type:
        return EVENTS.get(event_type, [])

    return dict(EVENTS)


# =========================
# CLEAR EVENTS
# =========================
def clear_events(event_type=None):

    if event_type:
        EVENTS[event_type] = []
    else:
        EVENTS.clear()
