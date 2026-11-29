"""parse() of scripts/aftermarket_pdf/dometic_ocr_parts_list.py on OCR text shaped like the RM2410 list (no page image needed)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

from dometic_ocr_parts_list import parse  # noqa: E402

PASS_A = """REFRIGERATOR MODEL RM2410 SERIES
CONTROL & BURNER COMPONENTS 7
A = 921930801 921931101
B = 921930901 921931201
Index# Part No. Description
70 2007648005 A B Retainer
102 2930463019 - B Terminal block, 3-W
107. 7353113215 A B Washer, E-ring
122 0173735010 _ B Heater, 125W/12V
6 2930715053 Holder, bottle .
2930715061 Holder, bottle
11 2931620005 Label, “Warning .. ."
"""

PASS_B_NO_LABELS = """CONTROL & BURNER COMPONENTS
921930801 921931101
921930901 921931201
"""


def test_rows_cells_and_heading():
    rows, heading, legend = parse(PASS_A)
    assert heading == "CONTROL & BURNER COMPONENTS"
    assert legend == {"A": ("921930801", "921931101"), "B": ("921930901", "921931201")}
    assert ("70", "2007648005", "A", "B", "Retainer") in rows
    assert ("102", "2930463019", "-", "B", "Terminal block, 3-W") in rows
    assert ("107", "7353113215", "A", "B", "Washer, E-ring") in rows
    # "_" read for the printed dash is a dash, not part of the description
    assert ("122", "0173735010", "-", "B", "Heater, 125W/12V") in rows
    # a second number under the same index keeps the index; trailing scan specks are dropped
    assert ("6", "2930715053", "", "", "Holder, bottle") in rows
    assert ("6", "2930715061", "", "", "Holder, bottle") in rows
    # printed ellipsis kept as "..."
    assert ("11", "2931620005", "", "", 'Label, "Warning ..."') in rows


def test_unlabelled_legend_needs_both_lines():
    _, _, legend = parse(PASS_B_NO_LABELS)
    assert legend == {"A": ("921930801", "921931101"), "B": ("921930901", "921931201")}
    _, _, one = parse("921930901 921931201\n")
    assert one == {}
