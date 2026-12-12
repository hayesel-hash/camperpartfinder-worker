"""Pure-function tests for scripts/aftermarket_pdf/apuljack_equivalent_line.py (synthetic text, no maker content)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import apuljack_equivalent_line as ae  # noqa: E402


def test_product_code_and_ean_with_space():
    t = ("Doc Ref: AE-FI-00001 V1.0\nInstallation instructions for replacement display for AES Acme RM100,\n"
         "RM(T)200 and RM300 (Equivalent to part number 123456789 or EAN 1234567890123)\nProduct Code: XYZ-APU-001-NE")
    assert ae.parse_text(t) == ("XYZ-APU-001-NE", "Acme", "123456789", "EAN 1234567890123", None, "AE-FI-00001 V1.0")


def test_part_number_label_and_ean_without_space():
    t = ("Installation Instructions for MES Acme Fridge Replacement Display for RM1, RM2 (Equivalent to part number\n"
         "987654321 or\nEAN1234567890123)\nPart Number: XYZ-APU-005-NE")
    code, brand, oem, ean, held, _ = ae.parse_text(t)
    assert (code, brand, oem, ean, held) == ("XYZ-APU-005-NE", "Acme", "987654321", "EAN1234567890123", None)


def test_no_brand_is_held():
    t = "Installation instructions for replacement display for RM1 (Equivalent to part number 111) Product Code: AB-12"
    code, brand, oem, _, held, _ = ae.parse_text(t)
    assert brand is None and oem is None and held.startswith("brand not exactly one word")


def test_two_brand_words_are_held():
    t = ("Installation instructions for replacement display for Acme and Bolt RM1 "
         "(Equivalent to part number 111) Product Code: AB-12")
    assert ae.parse_text(t)[4].startswith("brand not exactly one word")


def test_replaces_wording_is_not_read_here():
    t = "Replaces ACME NE189 Fuse Board\nProduct Code: PN12351"
    assert ae.parse_text(t)[4] == "no Product Code / Part Number or no Equivalent sentence"
