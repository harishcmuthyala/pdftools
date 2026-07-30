"""Add a searchable text layer to a scanned PDF using OCRmyPDF/Tesseract."""
import subprocess


def run(work_dir, inputs, params):
    if len(inputs) != 1:
        raise ValueError("ocr takes exactly one file")

    src = inputs[0]
    out = work_dir / f"{src.stem}_ocr.pdf"
    language = params.get("lang", "eng")

    if not language.replace("+", "").isalpha():
        raise ValueError("invalid language code")

    cmd = [
        "ocrmypdf",
        "--language", language,
        "--skip-text",        # leave pages that already have a text layer alone
        "--optimize", "1",
        str(src), str(out),
    ]

    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError(f"ocrmypdf failed: {proc.stderr[-300:]}")

    return [out]
