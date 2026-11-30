"""Synthetic tests for whale_plug_pump_sheet.py and thetford_optional_extras.py (invented numbers, no maker content)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import thetford_optional_extras as toe  # noqa: E402
import whale_plug_pump_sheet as wps  # noqa: E402


def test_whale_blocks_and_glued_tm():
    text = ("Your Whale Watermaster® with\nEasi-PushTM Plug includes:\n• Easi-PushTM Plug\n• Premium (EP9912) or High\n"
            "Flow Pump (EP9962)\n• Extra flexible hose\n"
            "Your Whale Watermaster® with\nEasi-Press TM Plug includes\n• High Flow Pump (EP9964)\n"
            "Compatible with Truma Crystal II (EP9999 is not in a block)")
    out = wps.parse(text)
    assert out == {"EP9912": "Whale Watermaster with Easi-Push Plug - Premium pump",
                   "EP9962": "Whale Watermaster with Easi-Push Plug - High Flow pump",
                   "EP9964": "Whale Watermaster with Easi-Press Plug - High Flow pump"}


def test_optional_extras_rows_sizes_dates_and_grey():
    items = [
        (62, 100, "A", False), (91, 100, "Closet flange (male thread)", False), (323, 100, "99620", False),
        (62, 140, "C", False), (91, 140, "Nipple", False), (302, 134, "99529", True), (302, 147, "203mm", True),
        (343, 134, "99648", False), (343, 147, "254mm", False),
        (62, 180, "J", False), (91, 176, "Lip seal", False), (91, 188, "< 30 March 2001", False), (323, 182, "99308", False),
    ]
    out = toe.build(items)
    assert out["99620"] == ("Closet flange (male thread)", "", "A")
    assert out["99529"] == ("Nipple 203mm", "not available anymore", "C")
    assert out["99648"] == ("Nipple 254mm", "", "C")
    assert out["99308"] == ("Lip seal (production date < 30 March 2001)", "", "J")
