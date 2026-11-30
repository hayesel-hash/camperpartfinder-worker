"""Synthetic tests for valterra_diamond_lists.py (invented numbers, no maker content)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import valterra_diamond_lists as vdl  # noqa: E402


def line(x, y, *words):
    """words: (x, text) pairs starting at x; a number token is flagged as such."""
    ws = [(wx, t, bool(vdl.NUM.match(t))) for wx, t in words]
    return {"kind": "line", "x": x, "y": y, "words": ws}


def test_rows_heading_subheading_and_columns():
    items = [
        {"kind": "head", "x": 36, "y": 70, "text": "TEST SWITCHES"},
        {"kind": "head", "x": 211, "y": 70, "text": "OTHER HEADING"},
        {"kind": "head", "x": 211, "y": 81, "text": "SECOND LINE"},
        line(36, 120, (36, "Spec paragraph text"), (80, "more")),
        {"kind": "sub", "x": 36, "y": 140, "text": "Single Size: 1.00” x 2.00”"},
        line(36, 151, (36, "DG9001VP"), (112, "White, 1/card")),
        line(36, 162, (36, "DG9002PB"), (112, "White, 3/bag")),
        line(211, 151, (211, "DG9101VP"), (288, "Black")),
    ]
    out = vdl.assemble(items, vdl.columns([36, 211]), 5)
    assert out["DG9001VP"]["description"] == "TEST SWITCHES - Single Size: 1.00” x 2.00” - White, 1/card"
    assert out["DG9002PB"]["description"].endswith("White, 3/bag")
    assert out["DG9101VP"]["description"] == "OTHER HEADING SECOND LINE - Black"


def test_wrapped_and_bare_numbers_held():
    items = [
        {"kind": "head", "x": 36, "y": 70, "text": "HARNESSES"},
        line(36, 100, (36, "DG9201VP"), (112, "4 wire harness for")),
        line(112, 111, (112, "4 terminal switch")),
        line(36, 125, (36, "DG9202VP"), (112, "Short")),
        line(36, 136, (36, "DG9203VP")),
        line(36, 147, (36, "DG9204VP"), (112, "DG9205VP")),
    ]
    out = vdl.assemble(items, vdl.columns([36]), 5)
    assert out["DG9201VP"] == {"hold": "description wraps onto the next line"}
    assert out["DG9202VP"]["description"] == "HARNESSES - Short"
    assert "hold" in out["DG9203VP"] and "hold" in out["DG9204VP"]


def test_norm_strips_leaders_and_soft_hyphens():
    assert vdl.norm(". . . . . . . . Black\t") == "Black"
    assert vdl.norm("ROCK\xadER  SWITCHES") == "ROCKER SWITCHES"


def test_tiles_band_title_attrs_colour_pack():
    import valterra_diamond_tiles as vdt
    ph = [
        {"x": 36, "x1": 150, "y": 238, "kind": "title", "text": "Overhead Use"},
        {"x": 36, "x1": 150, "y": 257, "kind": "attr", "text": "99 Lumen / .01 Amps"},
        {"x": 39, "x1": 90, "y": 297, "kind": "colour", "text": "Daylight 5500K"},
        {"x": 39, "x1": 70, "y": 309, "kind": "pack", "text": "2 Pack"},
        {"x": 39, "x1": 90, "y": 320, "kind": "num", "text": "DG99001VP"},
        {"x": 120, "x1": 170, "y": 309, "kind": "pack", "text": "2 Pack"},
        {"x": 120, "x1": 170, "y": 320, "kind": "num", "text": "DG99002VP"},      # no colour label above -> held
        {"x": 210, "x1": 300, "y": 238, "kind": "title", "text": "Side Mount"},
        {"x": 213, "x1": 260, "y": 297, "kind": "colour", "text": "Warm 3500K"},
        {"x": 213, "x1": 260, "y": 320, "kind": "num", "text": "DG99003VP"},      # no pack label -> held
    ]
    bands = [(36, 205, 555, 225, "LED Test Base Replacements - Also use for 93, 1003 based on fit")]
    out = vdt.assemble(ph, bands, 2)
    assert out["DG99001VP"]["description"] == \
        "LED Test Base Replacements - Overhead Use - 99 Lumen / .01 Amps - Daylight 5500K - 2 Pack"
    assert out["DG99002VP"] == {"hold": "no colour label straight above"}
    assert out["DG99003VP"] == {"hold": "no pack label straight above"}
