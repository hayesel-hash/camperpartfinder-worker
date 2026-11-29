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
