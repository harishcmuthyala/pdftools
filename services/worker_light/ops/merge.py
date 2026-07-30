"""Merge every input into one PDF, in the order given."""
from pypdf import PdfReader, PdfWriter


def run(work_dir, inputs, params):
    writer = PdfWriter()

    for path in inputs:
        reader = PdfReader(str(path))
        # An encrypted PDF reads as zero pages rather than raising, so a silent
        # check here prevents quietly dropping a file from the output.
        if reader.is_encrypted:
            raise ValueError(f"{path.name} is password protected")
        for page in reader.pages:
            writer.add_page(page)

    if len(writer.pages) == 0:
        raise ValueError("nothing to merge")

    out = work_dir / "merged.pdf"
    with open(out, "wb") as f:
        writer.write(f)
    return [out]
