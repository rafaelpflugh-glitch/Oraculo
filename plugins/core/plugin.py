def plugin(meta):

    def wrapper(func):

        func.plugin_meta = meta

        return func

    return wrapper
