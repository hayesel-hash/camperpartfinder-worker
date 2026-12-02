"""Pure-function tests for scripts/aftermarket_pdf/apuljack_replaces_line.py (synthetic text, no maker content)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import apuljack_replaces_line as ap  # noqa: E402


def test_list_with_commas_and_ampersand():
    t = "Thing\nProduct Code: XYZ-APU-001-NE\n1.\nOverview\nReplaces ACME PCB-1-MD, PCB-2-MD & PCB-3-MD.\nMore"
    code, brand, targets, held, _ = ap.parse_text(t)
    assert (code, brand, targets, held) == ("XYZ-APU-001-NE", "ACME", ["PCB-1-MD", "PCB-2-MD", "PCB-3-MD"], None)


def test_line_break_inside_sentence_and_private_spaces():
    t = "Product Code: AB-1\nReplaces ACME\nAB-9.\nDocÊRef:ÊAE-FI-00001ÊV1.2"
    code, brand, targets, held, ref = ap.parse_text(t)
    assert (brand, targets, held, ref) == ("ACME", ["AB-9"], None, "AE-FI-00001 V1.2")


def test_alternatives_are_held():
    _, _, targets, held, _ = ap.parse_text("Product Code: AB-1\nReplaces ACME X1 or X2.")
    assert targets == [] and held.startswith("alternatives")


def test_multiword_brand_is_held():
    _, _, targets, held, _ = ap.parse_text("Product Code: AB-1\nReplaces Big Co X1.")
    assert targets == [] and held.startswith("brand not")


def test_missing_product_code_is_held():
    assert ap.parse_text("Replaces ACME X1.")[3] == "no Product Code or no Replaces sentence"
