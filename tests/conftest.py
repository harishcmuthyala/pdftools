"""Fixtures. PDFs are generated, never committed — binaries in git are forever."""
import sys
from pathlib import Path

import pytest
from pypdf import PdfWriter

# Repo root on the path so `services.worker_light.ops` resolves. The service
# directories use underscores precisely so they are importable packages —
# with hyphens, or with two top-level `ops` packages, the imports collide.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def pdf_factory(tmp_path):
    def _make(name, pages):
        writer = PdfWriter()
        for _ in range(pages):
            writer.add_blank_page(width=200, height=200)
        path = tmp_path / name
        with open(path, "wb") as f:
            writer.write(f)
        return path
    return _make
