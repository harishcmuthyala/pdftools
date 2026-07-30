"""Split one PDF into ranges, or into single pages when no ranges are given."""
from pypdf import PdfReader, PdfWriter


def parse_ranges(spec, total):
    """'1-3,7' -> [(1, 3), (7, 7)]. One-based and inclusive, as users expect."""
    ranges = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, end = (int(x) for x in part.split("-", 1))
        else:
            start = end = int(part)
        if not 1 <= start <= end <= total:
            raise ValueError(f"range '{part}' is outside 1-{total}")
        ranges.append((start, end))
    if not ranges:
        raise ValueError("no valid ranges given")
    return ranges


def run(work_dir, inputs, params):
    if len(inputs) != 1:
        raise ValueError("split takes exactly one file")

    reader = PdfReader(str(inputs[0]))
    if reader.is_encrypted:
        raise ValueError("input is password protected")

    total = len(reader.pages)
    spec = params.get("ranges")
    ranges = parse_ranges(spec, total) if spec else [(i, i) for i in range(1, total + 1)]

    stem = inputs[0].stem
    outputs = []
    for start, end in ranges:
        writer = PdfWriter()
        for i in range(start - 1, end):      # pypdf indexes from zero
            writer.add_page(reader.pages[i])
        label = f"{start}" if start == end else f"{start}-{end}"
        out = work_dir / f"{stem}_p{label}.pdf"
        with open(out, "wb") as f:
            writer.write(f)
        outputs.append(out)

    return outputs
