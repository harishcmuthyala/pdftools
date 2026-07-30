"""Job queue and job state, both in Redis.

The queue is a plain Redis list. Deliberately not Celery: fewer moving parts,
and `LLEN` gives you queue depth in one call — which is the metric the workers
autoscale on. If you can't observe the backlog, you can't scale on it.
"""
import json
import time
import uuid

import redis

from shared import config

_r = None


def r():
    global _r
    if _r is None:
        _r = redis.from_url(config.REDIS_URL, decode_responses=True)
    return _r


def queue_key(name):
    return f"queue:{name}"


def job_key(job_id):
    return f"job:{job_id}"


def create(op, params, inputs):
    """Record a new job as queued and push it onto the right queue."""
    job_id = uuid.uuid4().hex
    job = {
        "id": job_id,
        "op": op,
        "status": "queued",
        "params": json.dumps(params),
        "inputs": json.dumps(inputs),
        "outputs": json.dumps([]),
        "error": "",
        "created_at": str(time.time()),
    }
    queue = config.OP_QUEUE[op]

    pipe = r().pipeline()
    pipe.hset(job_key(job_id), mapping=job)
    pipe.expire(job_key(job_id), config.JOB_TTL_SECONDS)
    pipe.lpush(queue_key(queue), job_id)
    pipe.execute()

    return job_id


def get(job_id):
    data = r().hgetall(job_key(job_id))
    if not data:
        return None
    data["params"] = json.loads(data.get("params") or "{}")
    data["inputs"] = json.loads(data.get("inputs") or "[]")
    data["outputs"] = json.loads(data.get("outputs") or "[]")
    return data


def claim(queue, timeout=5):
    """Block until a job appears, or return None so the loop can check for SIGTERM.

    BRPOP is atomic: two workers can never claim the same job.
    """
    item = r().brpop(queue_key(queue), timeout=timeout)
    if item is None:
        return None
    return item[1]


def mark_running(job_id, worker):
    r().hset(job_key(job_id), mapping={
        "status": "running", "worker": worker, "started_at": str(time.time()),
    })


def mark_done(job_id, output_keys):
    r().hset(job_key(job_id), mapping={
        "status": "done",
        "outputs": json.dumps(output_keys),
        "finished_at": str(time.time()),
    })


def mark_failed(job_id, message):
    r().hset(job_key(job_id), mapping={
        "status": "failed",
        "error": str(message)[:500],
        "finished_at": str(time.time()),
    })


def requeue(job_id, queue):
    """Put a job back when a worker is shutting down mid-flight."""
    r().hset(job_key(job_id), "status", "queued")
    r().rpush(queue_key(queue), job_id)


def depth(queue):
    """Queue depth — the number the worker autoscaler watches."""
    return r().llen(queue_key(queue))
