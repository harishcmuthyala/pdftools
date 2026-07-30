# Build from the repo root so shared/ is inside the context:
#   docker build -f services/web/Dockerfile -t pdftools-web .
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

# Dependencies before source, so editing code doesn't invalidate the install layer.
COPY services/web/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY shared/ ./shared/
COPY services/web/ ./

RUN useradd -m -u 10001 app
USER app

EXPOSE 8080
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8080"]
