 
from queue import Queue

from core.job import Job


# =========================
# GLOBAL JOB QUEUE
# =========================

_job_queue = Queue()


def enqueue_job(

    task_name,

    payload=None

):

    job = Job(

        task_name,

        payload

    )

    _job_queue.put(

        job

    )

    return job


def dequeue_job():

    if _job_queue.empty():

        return None

    return _job_queue.get()


def queue_size():

    return _job_queue.qsize()


def is_empty():

    return _job_queue.empty()
