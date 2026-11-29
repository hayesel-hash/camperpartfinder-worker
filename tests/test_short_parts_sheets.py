import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
from short_parts_sheets import alde_a_lines, ART, BG, DOM  # noqa: E402


def test_alde_sheet_lines_callouts_and_unnumbered_first_item():
    lines = [
        "1", "8", "Reservdelar till Alde Compact 3030",
        "Utbytespanna för ersättning av t.ex. frostskadade", "pannkroppar.", "Art. nr. 30309099",
        "1. Brännare komplett med tändstift och sensor.", "Art. nr. 3010301",
        "9. Lock på servicelucka.", "Art.nr. 3030012",
        "© Alde International Systems AB",
    ]
    assert alde_a_lines(lines) == [
        ("", "30309099", "Utbytespanna för ersättning av t.ex. frostskadade pannkroppar."),
        ("1", "3010301", "Brännare komplett med tändstift och sensor."),
        ("9", "3030012", "Lock på servicelucka."),
    ]


def test_patterns():
    assert ART.match("Art. nr. 3010301") and ART.match("Art.nr. 3030012") and not ART.match("Art. nr. 3010 301")
    assert BG.match("BG 2331").group(1) == "2331" and not BG.match("BG 70 Z")
    assert DOM.match("4460000044") and not DOM.match("S/O") and not DOM.match("BG2331")
