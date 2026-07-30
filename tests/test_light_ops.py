import pytest
from pypdf import PdfReader

from services.worker_light.ops import merge, split, rotate


def pages(path):
    return len(PdfReader(str(path)).pages)


def test_merge_concatenates(tmp_path, pdf_factory):
    a, b = pdf_factory("a.pdf", 3), pdf_factory("b.pdf", 2)
    out = merge.run(tmp_path, [a, b], {})
    assert len(out) == 1
    assert pages(out[0]) == 5


def test_merge_preserves_order(tmp_path, pdf_factory):
    files = [pdf_factory(f"{i}.pdf", i + 1) for i in range(3)]
    out = merge.run(tmp_path, files, {})
    assert pages(out[0]) == 1 + 2 + 3


def test_split_every_page(tmp_path, pdf_factory):
    src = pdf_factory("doc.pdf", 4)
    out = split.run(tmp_path, [src], {})
    assert len(out) == 4
    assert all(pages(p) == 1 for p in out)


def test_split_by_ranges(tmp_path, pdf_factory):
    src = pdf_factory("doc.pdf", 10)
    out = split.run(tmp_path, [src], {"ranges": "1-3,7,9-10"})
    assert [pages(p) for p in out] == [3, 1, 2]


def test_split_rejects_out_of_bounds(tmp_path, pdf_factory):
    src = pdf_factory("doc.pdf", 3)
    with pytest.raises(ValueError, match="outside"):
        split.run(tmp_path, [src], {"ranges": "1-99"})


def test_split_rejects_multiple_inputs(tmp_path, pdf_factory):
    a, b = pdf_factory("a.pdf", 1), pdf_factory("b.pdf", 1)
    with pytest.raises(ValueError):
        split.run(tmp_path, [a, b], {})


def test_rotate_sets_angle(tmp_path, pdf_factory):
    src = pdf_factory("doc.pdf", 2)
    out = rotate.run(tmp_path, [src], {"angle": 90})
    reader = PdfReader(str(out[0]))
    assert reader.pages[0].get("/Rotate") == 90


def test_rotate_rejects_bad_angle(tmp_path, pdf_factory):
    src = pdf_factory("doc.pdf", 1)
    with pytest.raises(ValueError, match="multiple of 90"):
        rotate.run(tmp_path, [src], {"angle": 45})
