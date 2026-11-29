"""Pure helpers of scripts/aftermarket_pdf/carefree_render_ocr_ipl.py (no tesseract or page image needed)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

from carefree_render_ocr_ipl import WL, _join, _lines, _num_ok  # noqa: E402


def _w(t, x0, x1, y0=0, y1=10):
    return {"t": t, "x0": x0, "x1": x1, "y0": y0, "y1": y1}


def test_whitelist_has_no_letter_o():
    assert "O" not in WL and "0" in WL and "-" in WL


def test_numbers_and_placeholders():
    for n in ("R062834-001", "901076", "GJ0005-3", "R014492-JV1", "901097HDB", "R00926MIL-A"):
        assert _num_ok(n) is None
    for n in ("R001642XXX", "R001246XXX-XXX", "R001173-XXX-XX"):
        assert _num_ok(n) == "colour / length placeholder"
    for n in ("NLA", "S", "TI", "SUPERSEDED"):
        assert _num_ok(n) == "not a part number"


def test_wide_gap_becomes_semicolon():
    ws = [_w("Front", 0, 40), _w("Panel", 45, 85), _w("10'", 300, 320), _w("Room", 325, 360)]
    assert _join(ws, 25) == "Front Panel; 10' Room"


def test_lines_cluster_by_centre():
    ls = _lines([_w("b", 50, 60, 1, 11), _w("a", 0, 10, 0, 10), _w("c", 0, 10, 30, 40)])
    assert [[w["t"] for w in l] for l in ls] == [["a", "b"], ["c"]]
