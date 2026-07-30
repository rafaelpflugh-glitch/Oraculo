from core.handler_registry import register_handlers

from core.handlers.memory_handlers import MEMORY_HANDLERS


def bootstrap_handlers():

    register_handlers(MEMORY_HANDLERS)


def bootstrap_all():

    bootstrap_handlers()
