"""Synthetic tests for the readers added / extended by the 9 Dec 2026 :19 intake run (no maker content)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import alko_catalogcreator as A  # noqa: E402
import knott_pos_tables as K  # noqa: E402
import thetford_sanitation_1013 as T  # noqa: E402
import webasto_accessories_matrix as W  # noqa: E402


def test_alko_catalogcreator_patterns():
    assert A.PART.match("2172660003") and A.PART.match("706004") and not A.PART.match("ETK0115-1")
    assert A.GROUP.match("ETK0115-1") and A.GROUP.match("807073-1") and A.GROUP.match("ETK0005")
    assert A.ITEM.match("16A") and A.ITEM.match("24") and not A.ITEM.match("PC")
    assert A._doubled("1122..1122..22002244") and not A._doubled("1225158")
    assert A.OLD.search("Old material number: 02.5021.80.82").group(1) == "02.5021.80.82"


def test_knott_english_header_and_templates():
    words = [(10, 100, 30, 110, "Pos"), (40, 100, 100, 110, "Description"), (300, 100, 330, 110, "Part"),
             (12, 120, 18, 130, "1"), (40, 120, 120, 130, "Split pin"), (300, 120, 350, 130, "D94.017"),
             (12, 140, 18, 150, "2"), (40, 140, 120, 150, "Hydraulic pipe"), (300, 140, 350, 150, "404137.XXX")]
    rows = K.read(words, 600)
    assert rows == [("1", "D94.017", "Split pin")]


def test_webasto_clean_joins_zero_width_breaks():
    assert W.clean("anti-​corrosion") == "anti-corrosion"
    assert W.clean("Air Top Evo 40/​55") == "Air Top Evo 40/55"


def test_thetford_sanitation_cells():
    toks = [(125, 133, 100.0, "3.", True), (138, 180, 100.0, "Waterfill cap", False),
            (297, 320, 100.0, "12901", False), (490, 500, 100.0, "79", False)]
    lines = T.cells_of(toks)
    rows, holds = T.read(lines, {"single": 297, "assembly": 395, "colour": 490})
    assert rows == [("12901", "Waterfill cap", "3", "79")] and holds == []
    assert T.CELLNUM.match("(PP 335) 07220").group("n") == "07220"
    assert T.CELLNUM.match("25817 (PP335)").group("q2") == "PP335"
