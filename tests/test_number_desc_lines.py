"""Tests for scripts/aftermarket_pdf/number_desc_lines.py and hella_catalogue.py on small synthetic pages
(the real Dometic / HELLA PDFs are not in git)."""
import os
import sys
import tempfile

import pytest

pymupdf = pytest.importorskip("pymupdf")
pdfplumber = pytest.importorskip("pdfplumber")

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import hella_catalogue as hc  # noqa: E402
import number_desc_lines as ndl  # noqa: E402


def _atwood_pdf(path):
    doc = pymupdf.open()
    p = doc.new_page(width=612, height=792)
    # two columns: number + description on one baseline, the right column on the same baselines
    rows_l = [("91602", "Gas Control valve with thermostat"), ("91604", "Relief Valve 1/2 in")]
    rows_r = [("91386", "6 gal., Arctic White"), ("93963", "10 gal., Black")]
    for i, ((nl, dl), (nr, dr)) in enumerate(zip(rows_l, rows_r)):
        y = 100 + 14 * i
        p.insert_text((60, y), nl, fontsize=9)
        p.insert_text((110, y), dl, fontsize=9)
        p.insert_text((330, y), nr, fontsize=9)
        p.insert_text((380, y), dr, fontsize=9)
    p.insert_text((60, 300), "MOBILE LIVING MADE EASY - 131", fontsize=9)
    doc.save(path)


def _hella_pdf(path):
    doc = pymupdf.open()
    p = doc.new_page(width=595, height=842)
    # first description line printed just above the number's baseline (Caraluna leaflet layout); the text
    # stream has the number first, then both description lines, as in the real leaflet
    p.insert_text((140, 111), "2VP 343 520-017", fontsize=9)
    p.insert_text((220, 100), "for vertical flush-fitting, left,", fontsize=9)
    p.insert_text((220, 111), "with pre-fitted 12 V bulbs", fontsize=9)
    p.insert_text((140, 151), "2VP 343 520-027", fontsize=9)
    p.insert_text((220, 140), "for vertical flush-fitting, right,", fontsize=9)
    p.insert_text((220, 151), "with pre-fitted 12 V bulbs", fontsize=9)
    p.insert_text((140, 200), "9Z2 999 127-668   TT/11.08", fontsize=7)  # brochure number: not alone on its line
    doc.save(path)


def test_atwood_two_passes_agree():
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "p131.pdf")
        _atwood_pdf(path)
        pat = ndl.PATTERNS["atwood5"]
        res = ndl.compare(ndl.pass_a(path, pat, None), ndl.pass_b(path, pat, None))
        got = {(r["number"], r["description"]) for r in res["agree"]}
        assert got == {("91602", "Gas Control valve with thermostat"), ("91604", "Relief Valve 1/2 in"),
                       ("91386", "6 gal., Arctic White"), ("93963", "10 gal., Black")}
        assert not res["a_only"] and not res["b_only"] and not res["desc_differ"]


def test_hella_numbers_unspaced_and_description_above():
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "caraluna.pdf")
        _hella_pdf(path)
        pat = ndl.PATTERNS["hella"]
        a = ndl.pass_a(path, pat, None)
        b = ndl.pass_b(path, pat, None)
        res = ndl.compare(a, b)
        assert [r["number"] for r in res["agree"]] == ["2VP343520-017", "2VP343520-027"]
        assert [r["printed"] for r in res["agree"]] == ["2VP 343 520-017", "2VP 343 520-027"]
        bdesc = {r["number"]: r["description"] for r in b}
        assert bdesc["2VP343520-017"] == "for vertical flush-fitting, left, with pre-fitted 12 V bulbs"
        assert "9Z2999127-668" not in {r["number"] for r in a + b}


def test_squash_maps_ligatures():
    assert ndl.squash("ﬂ ush-ﬁ tting") == ndl.squash("flush-fitting")


def _ln(x0, top, text, medium, x1=None):
    return {"x0": x0, "x1": x1 if x1 is not None else x0 + 5 * len(text), "top": top, "text": text, "medium": medium}


def test_hella_title_skips_spec_labels_and_spare_heading():
    lines = [
        _ln(236, 167, "Auxiliary driving lamp LED Light Bar 350", True),
        _ln(236, 185, "Power requirement: 25 watts", False),
        _ln(236, 221, "Rated voltage", True, x1=290), _ln(321, 221, "Multi-voltage (12/24 V)", False),
        _ln(236, 280, "1FJ 958 040-001", True, x1=300), _ln(321, 280, "Ref. 20, with plastic bracket", False),
        _ln(236, 300, "Spare parts/accessories", True),
        _ln(236, 315, "8HG 958 053-801", True, x1=300), _ln(321, 315, "1 plastic bracket", False),
        # a wrapped spec label: second line alone, followed by a number row (Medium) -> never a title
        _ln(236, 330, "Illuminance in the 1 m", True, x1=320), _ln(321, 330, "approx. 14 lux", False),
        _ln(236, 338, "range", True),
        _ln(236, 360, "8HG 958 128-811", True, x1=300), _ln(321, 360, "Holder set", False),
    ]
    hc._mark_alone(lines)
    assert hc._title_for(lines, 236, 280)[:2] == ("Auxiliary driving lamp LED Light Bar 350", False)
    assert hc._title_for(lines, 236, 315)[:2] == ("Auxiliary driving lamp LED Light Bar 350", True)
    assert hc._title_for(lines, 236, 360)[0] == "Auxiliary driving lamp LED Light Bar 350"
    row = {"title": "Caraluna II", "spare": False, "group": "", "description": "Left"}
    assert hc.name(row) == "Caraluna II: Left"
