from collections import defaultdict
import time


# =========================
# EVENT STORAGE
# =========================
EVENTS = defaultdict(list)

# =========================
# LISTENERS
# =========================
LISTENERS = defaultdict(list)


# =========================
# EMIT EVENT
# =========================
def emit(

    event_type,

    data=None

):

    if data is None:

        data = {}

    event = {

        "type": event_type,

        "data": data,

        "timestamp": time.time()

    }

    # salva histórico

    EVENTS[event_type].append(

        event

    )

    # push imediato

    for callback in LISTENERS[event_type]:

        try:

            callback(

                event

            )

        except Exception as e:

            print(

                f"[EVENT ERROR] {e}"

            )


# =========================
# SUBSCRIBE
# =========================
def subscribe(

    event_type,

    callback

):

    LISTENERS[event_type].append(

        callback

    )


# =========================
# UNSUBSCRIBE
# =========================
def unsubscribe(

    event_type,

    callback

):

    try:

        LISTENERS[event_type].remove(

            callback

        )

    except ValueError:

        pass


# =========================
# GET EVENTS
# DEBUG ONLY
# =========================
def get_events(

    event_type=None

):

    if event_type:

        return EVENTS.get(

            event_type,

            []

        )

    return dict(EVENTS)


# =========================
# LAST EVENT
# =========================
def get_last_event(

    event_type

):

    events = EVENTS.get(

        event_type,

        []

    )

    if events:

        return events[-1]

    return None


# =========================
# EVENT COUNT
# =========================
def count_events(

    event_type=None

):

    if event_type:

        return len(

            EVENTS.get(

                event_type,

                []

            )

        )

    return sum(

        len(v)

        for v in EVENTS.values()

    )


# =========================
# CLEAR
# =========================
def clear_events(

    event_type=None

):

    if event_type:

        EVENTS[event_type] = []

    else:

        EVENTS.clear()


# =========================
# REGISTER DEFAULT EVENTS
# =========================
DEFAULT_EVENTS = [

    "question_received",

    "answer_generated",

    "memory_updated",

    "skill_created",

    "skill_executed",

    "provider_degraded",

    "background_cycle",

    "architecture_warning",

    "meta_alert",

    "identity_changed",

    "personality_changed",

    "optimizer_signal"

]
