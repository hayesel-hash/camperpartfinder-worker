"""Pure-function tests for the Autodist MANUFACTURER-column table reader (9 Dec 2026)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import autodist_maker_column_tables as ad  # noqa: E402


def _w(x, y, text, width=20):
    return (x, y, x + width, y + 9, text)


HEADINGS = [
    (67, 47, 63, "4-WIRE FLAT CONNECTORS"),
    (53, 68, 84, "4-WIRE "), (53, 82, 98, "VEHICLE END"),
    (319, 72, 88, "4-WIRE "), (319, 86, 102, "TRAILER END"),
]


def _page():
    words = [
        # left header and rows, with a side-tab label at x 19 that must not start a row
        _w(58, 124, "PART"), _w(81, 124, "#"), _w(112, 124, "LENGTH"), _w(155, 124, "MANUFACTURER"),
        _w(58, 136, "648015"), _w(112, 136, "12”"), _w(155, 136, "Hopkins"), _w(246, 136, "2.85"), _w(288, 136, "G"),
        _w(19, 144, "hitches"),
        _w(58, 148, "OP242"), _w(112, 148, "48”"), _w(155, 148, "Optronics"), _w(246, 148, "4.75"), _w(288, 148, "G"),
        # right header and one row
        _w(320, 122, "PART"), _w(343, 122, "#"), _w(378, 122, "LENGTH"), _w(420, 122, "MANUFACTURER"),
        _w(320, 134, "PM5400A"), _w(378, 134, "12”"), _w(420, 134, "Peterson"), _w(512, 134, "6.95"), _w(548, 134, "G"),
        # a later heading-font line in the number column ends the table
        _w(58, 170, "4-WIRE"), _w(100, 170, "MATCHED"), _w(150, 170, "SET"),
    ]
    return ad._tables(words, HEADINGS, 305)


def test_rows_keep_maker_cell_and_heading():
    rows = {r["number"]: r for r in _page()}
    assert set(rows) == {"648015", "OP242", "PM5400A"}
    assert rows["OP242"]["maker"] == "Optronics" and rows["OP242"]["length"] == "48”"
    assert rows["OP242"]["heading"] == "4-WIRE VEHICLE END"
    assert rows["PM5400A"]["heading"] == "4-WIRE TRAILER END"
    assert rows["PM5400A"]["section"] == "4-WIRE FLAT CONNECTORS"


def test_side_tab_and_heading_lines_are_not_rows():
    numbers = [r["number"] for r in _page()]
    assert "hitches" not in numbers and "4-WIRE" not in numbers


def test_norm_collapses_heading_whitespace():
    r = {"number": "OP255", "maker": "Optronics", "length": "25’", "price": "18.25",
         "heading": "5-WIRE TRAILER  “Y”HARNESS", "section": "5-WIRE FLAT CONNECTORS"}
    assert ad.norm([r])[0][4] == "5-WIRE TRAILER “Y”HARNESS"
