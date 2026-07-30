# =====================================
# MEMORY RETENTION POLICY
# =====================================


IMMORTAL_CATEGORIES = [

    "identity",
    "preferences",
    "projects",
    "philosophy",
    "oraculo"

]


LONG_RETENTION = [

    "hardware",
    "photography"

]


SHORT_RETENTION = [

    "temporary",
    "chat"

]


def category_is_immortal(category):

    return category in IMMORTAL_CATEGORIES


def category_is_long_term(category):

    return category in LONG_RETENTION


def category_is_short_term(category):

    return category in SHORT_RETENTION
