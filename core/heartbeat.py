class Heartbeat:
    def __call__(self, *args, **kwargs):
        return True

heartbeat = Heartbeat()

