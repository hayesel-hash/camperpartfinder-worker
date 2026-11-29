"""Unit tests for the readers added by the 29 Nov 2026 00:49 (UK) Drive intake run (synthetic words, no maker content)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import dometic_au_item_table as au  # noqa: E402
import knott_pos_tables as kn  # noqa: E402


def w(x0, top, text, h=8.0, wd=None):
    return (x0, top, x0 + (wd or 6 * len(text)), top + h, text)


def test_knott_wrapped_description_goes_to_the_centred_row():
    words = [
        w(35, 450, "Pos"), w(54, 450, "Bezeichnung"), w(160, 446, "Bestell-"), w(160, 454, "nummer"),
        # row 1: two description lines, Pos and number on the cell centre
        w(54, 469, "Hub"), w(80, 469, "100x4/M12"), w(39, 473, "1"), w(156, 473, "AB123C002"), w(54, 477, "Height:"),
        w(80, 477, "72mm"),
        # row 2: one line
        w(39, 494, "2"), w(54, 494, "Cap"), w(164, 494, "47151"),
        # a row without an order number is not a row
        w(39, 515, "3"), w(54, 515, "on request"),
    ]
    rows = kn.read([(a, b, c, d, t) for a, b, c, d, t in words], 595)
    assert rows == [("1", "AB123C002", "Hub 100x4/M12 Height: 72mm"), ("2", "47151", "Cap")]


def test_knott_two_tables_side_by_side_stay_apart():
    words = [
        w(35, 450, "Pos"), w(54, 450, "Bezeichnung"), w(160, 446, "Bestell-"),
        w(203, 450, "Pos"), w(223, 450, "Bezeichnung"), w(329, 446, "Bestell-"),
        w(39, 473, "10"), w(54, 473, "Cable"), w(156, 473, "33921-1.06"),
        w(206, 473, "11"), w(223, 473, "Cable"), w(251, 473, "steel"), w(328, 473, "37086.06"),
    ]
    rows = kn.read(words, 595)
    assert sorted(rows) == [("10", "33921-1.06", "Cable"), ("11", "37086.06", "Cable steel")]


def test_knott_norm_drops_space_inside_brackets():
    assert kn.norm("Seilzug  (  730/ 940)") == "Seilzug (730/ 940)"


def test_dometic_au_item_header_in_block_is_not_the_table_header():
    words = [
        (27, 45, 60, 53, "Item"), (62, 45, 90, 53, "Code:"),  # header block, not the table
        (70, 120, 90, 130, "Item"), (93, 120, 105, 130, "No"), (147, 120, 200, 130, "Description"),
        (35, 161, 47, 173, "15"), (69, 161, 107, 173, "BG1520"), (147, 161, 183, 173, "SPRING"), (186, 161, 215, 173, "HOOK"),
        (35, 174, 47, 186, "20"),  # empty callout row
    ]
    assert au.rows_from_words([(a, b, d, t) for a, b, c, d, t in words]) == [("15", "BG1520", "SPRING HOOK")]
