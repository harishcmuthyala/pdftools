# PDF Tools

A microservices-based PDF processing platform that handles merge, split, rotate, compress, and OCR operations at scale.

## Architecture

- **Web API** (FastAPI) - Accepts uploads, queues jobs, returns status
- **Worker (Light)** - Handles merge, split, rotate using pypdf
- **Worker (Heavy)** - Handles compress, OCR using Ghostscript/Tesseract
- **Redis** - Job queue and state management
- **S3/MinIO** - File storage

## Quick Start

### Local Development
```bash
docker compose up --build
# Visit: http://localhost:8080/docs
```

### Production (AWS EKS)
```bash
# Deploy infrastructure with Terraform
cd terraform && terraform apply

# Deploy application
cd .. && ./scripts/deploy.sh
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for complete guide.

## Features

- ✅ Asynchronous processing (jobs queued, workers process in background)
- ✅ Horizontal scaling (Kubernetes HPA)
- ✅ Graceful shutdown (workers finish current job before exiting)
- ✅ Health checks (readiness/liveness probes)
- ✅ Infrastructure as Code (Terraform)
- ✅ CI/CD (GitHub Actions → ECR → EKS)

## Tech Stack

**Backend:** Python 3.12, FastAPI, pypdf, Ghostscript, Tesseract  
**Infrastructure:** Docker, Kubernetes (EKS), Terraform, Redis (ElastiCache), S3  
**Deployment:** GitHub Actions, AWS ECR, EKS  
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
