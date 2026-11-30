import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import schlegl_parts_tables as sp  # noqa: E402


def W(x0, y0, text):
    return (x0, y0, x0 + 5 * len(text), y0 + 8, text)


def test_line_rows_spaced_numbers_and_no_number_rows():
    band = [W(40, 100, "1"), W(80, 100, "Gehäuse"), W(150, 100, "Austausch"), W(200, 100, "nicht"), W(230, 100, "rentabel"),
            W(40, 110, "2"), W(80, 110, "Typenschild"), W(300, 110, "101"), W(320, 110, "214"),
            W(80, 120, "Handbremshebel"), W(160, 120, "kpl."), W(200, 120, "Pos.3+4+13"), W(300, 120, "100"), W(320, 120, "248")]
    rows, held = sp.read_band(band, 70, 290)
    assert rows == [("101214", "Typenschild"), ("100248", "Handbremshebel kpl. Pos.3+4+13")]
    assert not held


def test_single_number_band_is_one_cell():
    band = [W(40, 100, "Set"), W(55, 100, "1"), W(80, 100, "SET"), W(100, 100, "Bremsbackensatz"),
            W(80, 110, "bestehend"), W(130, 110, "aus"), W(150, 110, "Pos."), W(175, 110, "3+4"), W(300, 105, "105"), W(320, 105, "887")]
    rows, held = sp.read_band(band, 70, 290)
    assert rows == [("105887", "Set 1 - SET Bremsbackensatz bestehend aus Pos. 3+4")]


def test_orphan_line_holds_its_neighbour():
    band = [W(40, 100, "5"), W(80, 100, "Bolzen"), W(300, 100, "101"), W(320, 100, "927"),
            W(80, 110, "verzinkt"),
            W(40, 130, "6"), W(80, 130, "Splint"), W(300, 130, "101"), W(320, 130, "925")]
    rows, held = sp.read_band(band, 70, 290)
    assert rows == [("101925", "Splint")]
    assert any(h["number"] == "101927" for h in held)
