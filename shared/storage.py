"""Object storage. Nothing touches the container's own disk except scratch files.

This module exists because a container's filesystem is private and vanishes when
it stops. Any file that has to outlive a single request, or be visible to a
different container, lives here instead.
"""
import uuid
from pathlib import Path

import boto3
from botocore.config import Config

from shared import config

_client = None


def client():
    """One lazily-created S3 client per process."""
    global _client
    if _client is None:
        _client = boto3.client(
            "s3",
            endpoint_url=config.S3_ENDPOINT_URL,   # MinIO locally, None on AWS
            region_name=config.AWS_REGION,
            config=Config(signature_version="s3v4", retries={"max_attempts": 3}),
        )
    return _client


def key_for(job_id, filename, kind="input"):
    """Namespace every object by job so cleanup is a prefix delete."""
    safe = Path(filename).name.replace("/", "_")
    return f"jobs/{job_id}/{kind}/{uuid.uuid4().hex[:8]}-{safe}"


def upload_fileobj(fileobj, key, content_type="application/pdf"):
    client().upload_fileobj(
        fileobj, config.S3_BUCKET, key,
        ExtraArgs={"ContentType": content_type},
    )
    return key


def upload_file(path, key, content_type="application/pdf"):
    client().upload_file(
        str(path), config.S3_BUCKET, key,
        ExtraArgs={"ContentType": content_type},
    )
    return key


def download_to(key, dest_path):
    """Pull an object onto local scratch space so a library can read it."""
    dest_path = Path(dest_path)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    client().download_file(config.S3_BUCKET, key, str(dest_path))
    return dest_path


def presigned_url(key, expires=None):
    """A time-limited download link.

    The file is served by S3 directly, so a 40MB download never occupies one of
    your web containers for the length of the transfer.
    """
    return client().generate_presigned_url(
        "get_object",
        Params={"Bucket": config.S3_BUCKET, "Key": key},
        ExpiresIn=expires or config.DOWNLOAD_URL_TTL,
    )


def delete_prefix(prefix):
    """Used by the cleanup job. Nothing here is worth keeping."""
    s3 = client()
    paginator = s3.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=config.S3_BUCKET, Prefix=prefix):
        objects = [{"Key": o["Key"]} for o in page.get("Contents", [])]
        if objects:
            s3.delete_objects(Bucket=config.S3_BUCKET, Delete={"Objects": objects})


def ensure_bucket():
    """Create the bucket if missing. Convenience for local MinIO only."""
    s3 = client()
    try:
        s3.head_bucket(Bucket=config.S3_BUCKET)
    except Exception:
        s3.create_bucket(Bucket=config.S3_BUCKET)
