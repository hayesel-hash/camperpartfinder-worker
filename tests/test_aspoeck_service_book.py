"""Tests for scripts/aftermarket_pdf/aspoeck_service_book.py on small synthetic spreads (the real book is not in git)."""
import os
import sys
import tempfile

import pytest

pymupdf = pytest.importorskip("pymupdf")
pdfplumber = pytest.importorskip("pdfplumber")

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import aspoeck_service_book as asb  # noqa: E402


def _make_pdf(path):
    doc = pymupdf.open()
    # mounting-instruction spread: left header, right header, spare part box (number glued to "NO.:")
    p = doc.new_page(width=839, height=595)
    p.insert_text((180, 60), "ASS1, ASS2, ASS2.1 7 pin male", fontsize=15)
    p.insert_text((440, 60), "Mounting instruction SuperSeal 6 pin male", fontsize=15)
    p.insert_text((700, 130), "SPARE PART NO.:15-7002-114", fontsize=10)
    # standard-connector spread: two numbers per half, side tabs of 12 pt on both edges
    p = doc.new_page(width=839, height=595)
    p.insert_text((180, 60), "DIN 9680 3 pin", fontsize=15)
    p.insert_text((540, 60), "VBG 14 pin", fontsize=15)
    p.insert_text((16, 100), "DIN 9680", fontsize=12)
    p.insert_text((28, 114), "3 pin", fontsize=12)
    p.insert_text((784, 100), "VBG", fontsize=12)
    p.insert_text((778, 114), "14 pin", fontsize=12)
    for x, n in ((164, "13-3093-504"), (298, "13-3193-504"), (491, "13-3050-001"), (644, "13-3150-001")):
        p.insert_text((x, 104), n, fontsize=10)
    # back cover: the book's own number is not a row
    p = doc.new_page(width=839, height=595)
    p.insert_text((100, 100), "Part N.: 10-0350-027", fontsize=10)
    doc.save(path)


def test_two_passes_agree():
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "book.pdf")
        _make_pdf(path)
        a = asb.pass_a(pymupdf.open(path))
        with pdfplumber.open(path) as pdf:
            b = asb.pass_b(pdf)
        keep, diff = asb.agree(a, b)
        assert diff == []
        got = {(r["page"], r["number"], r["name"]) for r in keep}
        assert got == {
            (1, "15-7002-114", "SuperSeal 6 pin male"),
            (2, "13-3093-504", "DIN 9680 3 pin"),
            (2, "13-3193-504", "DIN 9680 3 pin"),
            (2, "13-3050-001", "VBG 14 pin"),
            (2, "13-3150-001", "VBG 14 pin"),
        }


def test_description():
    assert asb.description({"kind": "spare", "name": "Bayonet 2 pin female"}) == \
        "Bayonet 2 pin female - spare part (mounting instruction)"
    assert asb.description({"kind": "standard", "name": "ISO 1185 7 pin"}) == "ISO 1185 7 pin connector"
