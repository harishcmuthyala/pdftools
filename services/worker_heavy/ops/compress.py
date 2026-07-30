"""Compress a PDF with Ghostscript.

This is the operation that justifies a second image: Ghostscript is a large
system dependency the light worker never needs. It is also genuinely slow and
CPU-bound, which is why this queue scales separately.
"""
import subprocess

PRESETS = {
    "screen": "/screen",       # smallest, 72 dpi images
    "ebook": "/ebook",         # 150 dpi, a sensible default
    "printer": "/printer",     # 300 dpi
    "prepress": "/prepress",   # 300 dpi, colour preserved
}


def run(work_dir, inputs, params):
    if len(inputs) != 1:
        raise ValueError("compress takes exactly one file")

    preset = PRESETS.get(params.get("preset", "ebook"))
    if preset is None:
        raise ValueError(f"preset must be one of {sorted(PRESETS)}")

    src = inputs[0]
    out = work_dir / f"{src.stem}_compressed.pdf"

    cmd = [
        "gs", "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.4",
        f"-dPDFSETTINGS={preset}",
        "-dNOPAUSE", "-dQUIET", "-dBATCH",
        "-dSAFER",                       # refuse to touch the filesystem or shell
        f"-sOutputFile={out}", str(src),
    ]

    # Never run an external binary without a timeout. A malformed PDF can put
    # Ghostscript into a loop that would otherwise hold the container forever.
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if proc.returncode != 0 or not out.exists():
        raise RuntimeError(f"ghostscript failed: {proc.stderr[-300:]}")

    # Compression is not guaranteed. Returning a bigger file would be absurd.
    if out.stat().st_size >= src.stat().st_size:
        return [src]

    return [out]
