"""Pure helpers of scripts/aftermarket_pdf/dometic_render_ocr_list.py (no tesseract or page image needed)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

from dometic_render_ocr_list import NUM, LEG, _clean, _letter_cols  # noqa: E402


def _w(t, x):
    return {"t": t, "x0": x, "x1": x + 10, "y0": 0, "y1": 10, "line": (1, 1, 1)}


def test_letter_columns_accept_doubled_c_and_reject_out_of_order():
    line = [_w("Item", 10), _w("No.", 40), _w("Part", 80), _w("No.", 110), _w("A", 200), _w("B", 240),
            _w("Cc", 280), _w("D", 320), _w("Description", 380)]
    assert [c for c, _ in _letter_cols(line)] == ["A", "B", "C", "D"]
    assert _letter_cols([_w("A", 10), _w("C", 50)]) is None
    assert _letter_cols([_w("A", 10)]) is None


def test_numbers_and_legend_patterns():
    for n in ("2951888003", "3108706.130", "20010.000", "306342.003"):
        assert NUM.match(n)
    for n in ("292621260", "3100261", "3108706.13", "29512401061"):
        assert not NUM.match(n)
    assert LEG.findall("921131011 921131012\n3106581.006 x 3108705.702") == [
        "921131011", "921131012", "3106581.006", "3108705.702"]


def test_clean_keeps_printed_final_period():
    assert _clean("Electrode,  ign. ") == "Electrode, ign."
    assert _clean("Label, “Warning” |") == 'Label, "Warning"'
