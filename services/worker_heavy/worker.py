"""Heavy worker: operations that need Ghostscript or Tesseract."""
from shared.runner import run_forever
from ops import compress, ocr

REGISTRY = {
    "compress": compress.run,
    "ocr": ocr.run,
}

if __name__ == "__main__":
    run_forever("heavy", REGISTRY)
