# PDF Tools

A microservices-based PDF processing platform that handles merge, split, rotate, compress, and OCR operations at scale.

## Architecture

- **Web API** (FastAPI) - Accepts uploads, queues jobs, returns status
- **Worker (Light)** - Handles merge, split, rotate using pypdf
- **Worker (Heavy)** - Handles compress, OCR using Ghostscript/Tesseract
- **Redis** - Job queue and state management
- **S3/MinIO** - File storage

## Quick Start

```bash
# Start all services locally
docker compose up --build

# Visit API docs
open http://localhost:8080/docs

# Upload PDFs for merge
curl -X POST http://localhost:8080/api/merge \
  -F "files=@file1.pdf" \
  -F "files=@file2.pdf"

# Check job status
curl http://localhost:8080/api/jobs/{job_id}
```

## Features

- ✅ Asynchronous processing (jobs queued, workers process in background)
- ✅ Horizontal scaling (spin up more workers based on queue depth)
- ✅ Graceful shutdown (workers finish current job before exiting)
- ✅ Health checks (readiness/liveness probes)
- ✅ Containerized (Docker + ECS/Fargate ready)
- ✅ CI/CD (GitHub Actions → ECR)

## Tech Stack

**Backend:** Python 3.12, FastAPI, pypdf, Ghostscript, Tesseract  
**Infrastructure:** Docker, Redis, S3/MinIO  
**Deployment:** GitHub Actions, AWS ECR, ECS/Fargate (planned)  
**Testing:** pytest

## Development

```bash
# Run tests
pytest tests/ -v

# Run specific service
docker compose up web

# View logs
docker compose logs -f worker-light
```

## API Endpoints

- `POST /api/merge` - Merge multiple PDFs
- `POST /api/split` - Split PDF into pages
- `POST /api/rotate` - Rotate PDF pages
- `POST /api/compress` - Compress PDF size
- `POST /api/ocr` - Extract text via OCR
- `GET /api/jobs/{id}` - Check job status
- `GET /healthz` - Liveness probe
- `GET /readyz` - Readiness probe

## Project Structure

```
pdftools/
├── services/
│   ├── web/              # FastAPI server
│   ├── worker_light/     # Light operations (pypdf)
│   └── worker_heavy/     # Heavy operations (Ghostscript/Tesseract)
├── shared/               # Common code (config, jobs, storage, runner)
├── tests/                # Integration tests
└── docker-compose.yml    # Local development stack
```
