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


def test_replacement_for_title_line():
    t = "Doc Ref: AE-UI-00001 V1.0\nAB12 Ultra\nReplacement for ACME PS1 and PS2  \n \nProduct Code: XYZ-APU-001-NE - Version 4.0\n"
    code, brand, targets, held, ref = ap.parse_text(t)
    assert (code, brand, targets, held, ref) == ("XYZ-APU-001-NE", "ACME", ["PS1", "PS2"], None, "AE-UI-00001 V1.0")


def test_replacement_for_slash_shorthand_is_held():
    _, _, targets, held, _ = ap.parse_text("Replacement for ACME PS1/6\nProduct Code: XYZ-1")
    assert targets == [] and held.startswith("alternatives")


def test_replacement_pcb_for_the_panel_does_not_match():
    t = "Replacement PCB for the ACME 2B Control Panel\nProduct Code: XYZ-1\nis a direct replacement for the ACME 2B panel"
    assert ap.parse_text(t)[3] == "no Product Code or no Replaces sentence"
