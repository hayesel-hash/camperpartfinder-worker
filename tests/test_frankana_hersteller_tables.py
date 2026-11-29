"""Unit tests for scripts/aftermarket_pdf/frankana_hersteller_tables.py (29 Nov 2026 01:49 UK Drive intake run).
Synthetic values only, no maker content."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import frankana_hersteller_tables as ff  # noqa: E402


def test_maker_comes_from_the_contents_page_ranges_only():
    assert ff.maker_of(11) == "Fiamma"
    assert ff.maker_of(158) == "Thetford"
    assert ff.maker_of(196) == "Truma"
    assert ff.maker_of(305) is None  # "Truma, Dometic 305": two makers on one entry
    assert ff.maker_of(124) is None  # category page (cables, brake shoes) names no maker
    assert ff.maker_of(250) == "Thule"


def test_frankana_stock_numbers_are_recognised_but_never_parts():
    for t in ("071/422", "071/322-1", "071/370-L", "DO-71450", "TH-12345", "CAN-123", "C-4000021", "B-603613"):
        assert ff.ART.match(t), t
    for t in ("98655-205", "Art-Nr.", "für"):
        assert not ff.ART.match(t), t


def test_row_needs_one_hersteller_token_and_a_name():
    labels = ["für", "Hersteller-Nr.", "Art-Nr."]
    n, d = ff.make_row({"_desc": ["Endkappe", "links"], "für": ["F45,", "F65"], "Hersteller-Nr.": ["12345-678"],
                        "Art-Nr.": ["071/001"]}, labels, "Model X", True)
    assert n == "12345-678" and d == "Endkappe links [für: F45, F65] [Model X]"
    # two tokens in the number cell (text running into it) -> not a row
    n, why = ff.make_row({"_desc": ["Cap"], "Hersteller-Nr.": ["rechts", "12345-678"]}, labels, "", True)
    assert n is None and why.startswith("hersteller cell")
    # tables without a description column (fridge pages) take the heading as the name, once
    n, d = ff.make_row({"für": ["RM", "7XX1"], "Hersteller-Nr.": ["1234567890"]}, labels, "Thermostat knob", False)
    assert n == "1234567890" and d == "Thermostat knob [für: RM 7XX1]"
    n, why = ff.make_row({"Hersteller-Nr.": ["1234567890"]}, labels, "", False)
    assert n is None and why == "no description"


def test_heading_prefers_the_column_heading_and_adds_the_page_title():
    hs = [(31, 100, 200, "Heater S 1", 15.0), (31, 680, 150, "Flue", 12.0), (295, 730, 400, "Cover", 12.0)]
    assert ff.heading_for(hs, 31, 300, 700) == "Heater S 1 - Flue"
    assert ff.heading_for(hs, 295, 560, 750) == "Heater S 1 - Cover"
    # right-hand table with no heading in its column: the heading just above (any column) is used
    hs2 = [(31, 697, 200, "Toilet 465", 12.0)]
    assert ff.heading_for(hs2, 300, 560, 720) == "Toilet 465"
    assert ff.heading_for(hs2, 300, 560, 900) == ""


def test_wrapped_product_heading_is_one_heading():
    # (x0, y0, x1, y1, text, bold, size, colour): a 12 pt heading wrapped onto two lines 15 pt apart, a second heading
    # far below at the same x, and a heading in the right-hand column. Synthetic words.
    w = lambda x0, y0, t: (x0, y0, x0 + 6 * len(t), y0 + 12, t, True, 12.0, 0)
    words = [w(40, 600, "Knob"), w(70, 600, "black"), w(110, 600, "for"), w(40, 615, "Hobs"),
             w(40, 700, "Grid"), w(420, 600, "Cap")]
    hs = sorted(ff.headings(words), key=lambda h: (h[0], h[1]))
    assert [h[3] for h in hs] == ["Knob black for Hobs", "Grid", "Cap"]
    assert hs[0][1] == 615  # keeps the last line's y, so the nearest heading above a table still finds it


def test_edition_2021_header_label_and_contents_page():
    """29 Nov 2026 23:19 run: the 2021/2022 edition prints "Hersteller Nr." and has its own contents page."""
    assert ff.norm_label("Hersteller Nr.") == "Hersteller-Nr."
    assert ff.norm_label("Hersteller-Nr.") == "Hersteller-Nr."
    assert ff.norm_label("Art-Nr.") == "Art-Nr."
    saved = ff.MAKER_PAGES
    try:
        ff.MAKER_PAGES = ff.MAKER_PAGES_2021
        assert ff.maker_of(61) == "REMIS"      # Remis 61 - 63
        assert ff.maker_of(150) == "Thetford"  # Toiletten Thetford 141 - 165
        assert ff.maker_of(174) == "Truma"     # Heizen Truma
        assert ff.maker_of(280) == "CAN"
        assert ff.maker_of(55) is None         # EuroCarry: not a DB manufacturer
        assert ff.maker_of(116) is None        # Spiegel: category page
    finally:
        ff.MAKER_PAGES = saved
    assert ff.maker_of(61) == "Fiamma"         # default (2023/24) mapping unchanged
