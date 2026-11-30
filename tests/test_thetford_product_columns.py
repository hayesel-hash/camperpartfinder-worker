import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import alko_eti_sheet as eti  # noqa: E402
import thetford_product_columns as tpc  # noqa: E402


def W(x0, y0, text, w=None, h=9):
    return (x0, y0, x0 + (w if w is not None else 5 * len(text)), y0 + h, text)


def test_cards_titles_variants_and_footnote():
    words = [
        W(200, 40, "Widgets"),  # page heading over the second card (narrow)
        W(150, 60, "Set"), W(150, 70, "A1"),
        W(275, 60, "Set"), W(275, 70, "B2*"),
        W(330, 30, "Discover"), W(372, 30, "our"), W(390, 30, "current"), W(430, 30, "range"),  # wide heading line
        W(30, 120, "Compatible"), W(82, 120, "with"), W(150, 120, "A1"), W(277, 120, "B2"),
        W(45, 150, "Part"), W(67, 150, "number"),
        W(145, 150, "1234567"), W(245, 145, "7654321"), W(250, 156, "Left", h=8), W(285, 145, "7654322"), W(290, 156, "Right", h=8),
        W(150, 300, "*"), W(160, 300, "B2 sets need a conversion."),
    ]
    rows, held = tpc.read_words(words, 842)
    assert not held
    d = dict(rows)
    assert d["1234567"] == "Set A1 (compatible with A1)"
    assert d["7654321"].startswith("Set B2 - Left")
    assert d["7654321"].endswith("[* B2 sets need a conversion.]")
    assert d["7654322"].startswith("Set B2 - Right")


class _R:
    def __init__(self, cells):
        self.cells = cells
        live = [c for c in cells if c]
        self.bbox = (min(c[0] for c in live), min(c[1] for c in live), max(c[2] for c in live), max(c[3] for c in live))


def test_eti_side_by_side_halves_split():
    hdr = _R([(0, 0, 30, 10), (30, 0, 150, 10), (150, 0, 200, 10), None, (210, 0, 240, 10), (240, 0, 360, 10), (360, 0, 410, 10)])
    r1 = _R([(0, 10, 30, 20), (30, 10, 150, 20), (150, 10, 200, 20), None, (210, 10, 240, 20), (240, 10, 360, 20), (360, 10, 410, 20)])
    r2 = _R([None, None, None, None, (210, 20, 240, 30), (240, 20, 360, 30), (360, 20, 410, 30)])
    words = [(5, 2, 20, 8, "Pos."), (215, 2, 230, 8, "Pos.")]
    groups = eti._column_groups([hdr, r1, r2], words)
    assert len(groups) == 2
    assert len(groups[0]) == 2 and len(groups[1]) == 3
    assert all(len(r.cells) == 3 for g in groups for r in g)
