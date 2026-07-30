import uuid
import time


class Job:

    def __init__(

        self,

        task_name: str,

        payload=None

    ):

        self.id = str(

            uuid.uuid4()

        )

        self.task_name = task_name

        self.payload = payload

        self.status = "queued"

        self.created_at = time.time()

        self.started_at = None

        self.finished_at = None

        self.result = None

        self.error = None


    def start(self):

        self.status = "running"

        self.started_at = time.time()


    def finish(self, result):

        self.status = "finished"

        self.finished_at = time.time()

        self.result = result


    def fail(self, error):

        self.status = "error"

        self.finished_at = time.time()

        self.error = str(error)


    def to_dict(self):

        return {

            "id": self.id,

            "task_name": self.task_name,

            "status": self.status,

            "payload": self.payload,

            "created_at": self.created_at,

            "started_at": self.started_at,

            "finished_at": self.finished_at,

            "result": self.result,

            "error": self.error

        }
