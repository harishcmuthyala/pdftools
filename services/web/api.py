"""HTTP layer. Accepts uploads, enqueues work, reports status.

This service never does PDF work. It must stay fast and predictable, because a
request that blocks for thirty seconds occupies a worker thread the whole time.
Its job is to put bytes in S3, put an id on a queue, and answer quickly.
"""
import json

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from shared import config, jobs, storage

app = FastAPI(title="pdftools", version="0.1.0")

_ready = False


@app.on_event("startup")
def startup():
    """Only report ready once dependencies actually answer."""
    global _ready
    try:
        jobs.r().ping()
        storage.client().head_bucket(Bucket=config.S3_BUCKET)
        _ready = True
        print("dependencies reachable — ready", flush=True)
    except Exception as exc:
        print(f"not ready: {exc}", flush=True)


@app.get("/healthz")
def healthz():
    """Liveness: is the process alive? Never checks dependencies — a Redis blip
    should not cause the orchestrator to kill a perfectly good container."""
    return {"status": "ok"}


@app.get("/readyz")
def readyz():
    """Readiness: should this container receive traffic right now?"""
    try:
        jobs.r().ping()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"redis unreachable: {exc}")
    if not _ready:
        raise HTTPException(status_code=503, detail="starting")
    return {"status": "ready"}


@app.get("/metrics/queues")
def queue_depth():
    """What the worker autoscaler reads."""
    return {q: jobs.depth(q) for q in ("light", "heavy")}


def _validate(files):
    if not files:
        raise HTTPException(400, "no files uploaded")
    if len(files) > config.MAX_FILES_PER_JOB:
        raise HTTPException(400, f"at most {config.MAX_FILES_PER_JOB} files per job")

    for f in files:
        # Size is checked by streaming, not by trusting a header.
        f.file.seek(0, 2)
        size = f.file.tell()
        f.file.seek(0)
        if size == 0:
            raise HTTPException(400, f"{f.filename} is empty")
        if size > config.MAX_UPLOAD_BYTES:
            raise HTTPException(413, f"{f.filename} exceeds {config.MAX_UPLOAD_BYTES} bytes")

        # Cheap magic-byte check. Not security, just a fast rejection of the
        # obviously wrong. The worker still runs on the assumption of hostility.
        head = f.file.read(5)
        f.file.seek(0)
        if head != b"%PDF-":
            raise HTTPException(400, f"{f.filename} is not a PDF")


@app.post("/api/{op}")
async def submit(op: str, files: list[UploadFile] = File(...), params: str = Form("{}")):
    """Submit a job. Returns immediately with an id — the work happens elsewhere."""
    if op not in config.OP_QUEUE:
        raise HTTPException(404, f"unknown operation '{op}'")

    try:
        parsed = json.loads(params)
    except json.JSONDecodeError:
        raise HTTPException(400, "params must be valid JSON")

    _validate(files)

    job_id = jobs.create(op, parsed, [])          # reserve an id for the S3 prefix

    keys = []
    for f in files:
        key = storage.key_for(job_id, f.filename, kind="input")
        storage.upload_fileobj(f.file, key)
        keys.append(key)

    jobs.r().hset(jobs.job_key(job_id), "inputs", json.dumps(keys))

    return JSONResponse(
        status_code=202,                          # accepted, not completed
        content={"job_id": job_id, "status": "queued", "poll": f"/api/jobs/{job_id}"},
    )


@app.get("/api/jobs/{job_id}")
def job_status(job_id: str):
    job = jobs.get(job_id)
    if job is None:
        raise HTTPException(404, "job not found or expired")

    body = {
        "job_id": job["id"],
        "op": job["op"],
        "status": job["status"],
        "error": job["error"] or None,
    }
    if job["status"] == "done":
        # Links point straight at S3, so a large download never ties up this
        # container for the length of the transfer.
        body["downloads"] = [storage.presigned_url(k) for k in job["outputs"]]
    return body
