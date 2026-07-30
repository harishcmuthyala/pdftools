"""Every tunable in one place, read from the environment.

The same image runs in dev and prod; only these values differ.
"""
import os

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

S3_BUCKET = os.environ.get("S3_BUCKET", "pdftools")
S3_ENDPOINT_URL = os.environ.get("S3_ENDPOINT_URL") or None   # MinIO locally, unset on AWS
AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")

MAX_UPLOAD_BYTES = int(os.environ.get("MAX_UPLOAD_BYTES", 50 * 1024 * 1024))
MAX_FILES_PER_JOB = int(os.environ.get("MAX_FILES_PER_JOB", 20))
MAX_PAGES = int(os.environ.get("MAX_PAGES", 2000))
JOB_TTL_SECONDS = int(os.environ.get("JOB_TTL_SECONDS", 3600))
DOWNLOAD_URL_TTL = int(os.environ.get("DOWNLOAD_URL_TTL", 900))

# Which queue each operation goes to. This mapping IS the routing layer:
# light ops need only pypdf, heavy ops need Ghostscript or Tesseract.
OP_QUEUE = {
    "merge": "light",
    "split": "light",
    "rotate": "light",
    "compress": "heavy",
    "ocr": "heavy",
}
