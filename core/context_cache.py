from core.identity_engine import build_identity_context
from core.personality_engine import build_personality_context
from core.memory_profile import build_profile_context
from core.conversation_summary import load_summary


# =========================
# CACHE
# =========================
_identity = None
_personality = None
_profile = None
_summary = None


# =========================
# LOAD STATIC CONTEXT
# =========================
def load_static_context():

    global _identity
    global _personality
    global _profile
    global _summary

    if _identity is None:

        _identity = build_identity_context()

    if _personality is None:

        _personality = build_personality_context()

    if _profile is None:

        _profile = build_profile_context()

    if _summary is None:

        _summary = load_summary()


# =========================
# GETTERS
# =========================
def get_identity():

    load_static_context()

    return _identity


def get_personality():

    load_static_context()

    return _personality


def get_profile():

    load_static_context()

    return _profile


def get_summary():

    load_static_context()

    return _summary


# =========================
# FORCE RELOAD
# =========================
def reload_static_context():

    global _identity
    global _personality
    global _profile
    global _summary

    _identity = None
    _personality = None
    _profile = None
    _summary = None

    load_static_context()
