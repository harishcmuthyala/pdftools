"""Rotate every page by a multiple of 90 degrees."""
from pypdf import PdfReader, PdfWriter


def run(work_dir, inputs, params):
    angle = int(params.get("angle", 90))
    if angle % 90 != 0:
        raise ValueError("angle must be a multiple of 90")

    reader = PdfReader(str(inputs[0]))
    if reader.is_encrypted:
        raise ValueError("input is password protected")

    writer = PdfWriter()
    for page in reader.pages:
        page.rotate(angle)
        writer.add_page(page)

    out = work_dir / "rotated.pdf"
    with open(out, "wb") as f:
        writer.write(f)
    return [out]
