# No system packages at all. pypdf is pure Python, so this image stays small.
#   docker build -f services/worker_light/Dockerfile -t pdftools-worker-light .
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

COPY services/worker_light/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY shared/ ./shared/
COPY services/worker_light/ ./

RUN useradd -m -u 10001 app
USER app

# SIGTERM handled in shared/runner.py: finish the current job, then exit.
CMD ["python", "worker.py"]
