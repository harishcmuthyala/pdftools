# The reason this image exists. Ghostscript and Tesseract are large system
# dependencies the light worker must never carry.
#   docker build -f services/worker_heavy/Dockerfile -t pdftools-worker-heavy .
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
        ghostscript \
        tesseract-ocr \
        tesseract-ocr-eng \
        qpdf \
        unpaper \
    && rm -rf /var/lib/apt/lists/*

COPY services/worker_heavy/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY shared/ ./shared/
COPY services/worker_heavy/ ./

RUN useradd -m -u 10001 app
USER app

CMD ["python", "worker.py"]
