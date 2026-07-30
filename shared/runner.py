"""The worker loop, shared by both worker services.

Each service supplies only a queue name and a registry of operations. Everything
about claiming work, scratch space, error handling and shutdown lives here so the
two workers can't drift apart.
"""
import os
import signal
import shutil
import socket
import tempfile
import traceback
from pathlib import Path

from shared import jobs, storage

_stopping = False


def _handle_sigterm(signum, frame):
    """Finish the job in hand, then exit. Don't abandon work mid-flight."""
    global _stopping
    _stopping = True
    print("SIGTERM received — will exit after the current job", flush=True)


def run_forever(queue, registry):
    """
    queue    -- 'light' or 'heavy'
    registry -- {'merge': fn, ...} where fn(work_dir, input_paths, params) -> [Path]
    """
    signal.signal(signal.SIGTERM, _handle_sigterm)
    signal.signal(signal.SIGINT, _handle_sigterm)

    worker_id = f"{socket.gethostname()}:{os.getpid()}"
    print(f"worker {worker_id} listening on queue '{queue}' ops={list(registry)}", flush=True)

    while not _stopping:
        job_id = jobs.claim(queue, timeout=5)   # short timeout so we notice SIGTERM
        if job_id is None:
            continue

        if _stopping:
            jobs.requeue(job_id, queue)         # don't start work we can't finish
            break

        _run_one(job_id, queue, registry, worker_id)

    print(f"worker {worker_id} exiting cleanly", flush=True)


def _run_one(job_id, queue, registry, worker_id):
    job = jobs.get(job_id)
    if job is None:
        print(f"job {job_id} expired before it ran", flush=True)
        return

    op = job["op"]
    fn = registry.get(op)
    if fn is None:
        jobs.mark_failed(job_id, f"this worker cannot handle '{op}'")
        return

    jobs.mark_running(job_id, worker_id)
    work_dir = Path(tempfile.mkdtemp(prefix=f"{op}-"))

    try:
        # Pull inputs out of S3 onto scratch space the libraries can read.
        local_inputs = []
        for key in job["inputs"]:
            dest = work_dir / Path(key).name
            storage.download_to(key, dest)
            local_inputs.append(dest)

        outputs = fn(work_dir, local_inputs, job["params"])

        keys = []
        for path in outputs:
            key = storage.key_for(job_id, Path(path).name, kind="output")
            storage.upload_file(path, key)
            keys.append(key)

        jobs.mark_done(job_id, keys)
        print(f"{job_id} {op} ok -> {len(keys)} file(s)", flush=True)

    except Exception as exc:
        traceback.print_exc()
        jobs.mark_failed(job_id, exc)

    finally:
        # Scratch space is per-job. Leaking it fills the container's disk.
        shutil.rmtree(work_dir, ignore_errors=True)
