"""Unit tests for ifor_williams_code_desc.py (synthetic words, no maker content) and the drop-key exchange helper."""
import hashlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "supplied"))

import ifor_williams_code_desc as iw  # noqa: E402
import dh_drop_key as dh  # noqa: E402


def w(x0, top, text, bold=False, size=6.3, wd=None):
    return (x0, top, x0 + (wd or 3.2 * len(text)), top + 8.5, text, bold, size)


def rows(words):
    return iw.rows_from_lines((iw.group(words, 6.0), (6.0, 6.7)))


def test_code_row_with_wrapped_description_and_a_code_inside_the_text():
    words = [
        w(45, 100, "AB1001", True), w(81, 100, "Widget", True), w(105, 100, "Head.", True), w(128, 100, "Fits"),
        w(81, 108.5, "the"), w(95, 108.5, "XY1"), w(110, 108.5, "unit."),
        # a reference code at the description indent is description text, not a row
        w(81, 117, "Requires"), w(120, 117, "AB1002", True), w(150, 117, "shim."),
        w(45, 130, "AB1002", True), w(81, 130, "Shim.", True),
        # a drawing callout (5.4 pt) left of a code is ignored
        w(38, 130, "2", True, 5.4),
    ]
    got = [(c, d) for c, d, _, _ in rows(words)]
    assert got == [("AB1001", "Widget Head. Fits the XY1 unit. Requires AB1002 shim."), ("AB1002", "Shim.")]


def test_right_column_and_table_cells_are_kept_apart():
    words = [
        w(45, 100, "AB2001", True), w(71, 100, "Cable.", True), w(95, 100, "Type"), w(110, 100, "1."),
        w(218, 100, "1300"), w(246, 100, "1000"),  # Inner / Outer cells on the code's baseline
        w(312, 100, "CD3001", True), w(348, 100, "Bracket.", True), w(380, 100, "Left"), w(398, 100, "hand."),
    ]
    got = {c: (d, cells) for c, d, _, cells in rows(words)}
    assert got["CD3001"] == ("Bracket. Left hand.", "")
    assert got["AB2001"] == ("Cable. Type 1.", "1300 1000")


def test_norm_joins_ligature_artefacts_and_spacing():
    assert iw.norm("To ﬁ t the Retroﬁ t kit .") == "To fit the Retrofit kit."
    assert iw.norm("fi tted and profi le") == "fitted and profile"
    assert iw.name_of("Coupling Head. Replacement head.") == "coupling head"


def test_dh_exchange_gives_both_sides_the_same_key():
    a, b = 12345678901234567890, 98765432109876543210
    shared_a = pow(pow(2, b, dh.P), a, dh.P)
    shared_b = pow(pow(2, a, dh.P), b, dh.P)
    assert hashlib.sha256(str(shared_a).encode()).digest() == hashlib.sha256(str(shared_b).encode()).digest()
    assert dh.P.bit_length() == 2048


def test_boeckmann_title_number_description_rows():
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
    import boeckmann_catalogue as bk
    lines = [
        (197, 100, "Widget Ring 45 mm", True), (197, 112, "1000001", False),
        (197, 125, "Widget ring complete 45 mm, for", False), (197, 138, "drawbar KX 20", False),
        (197, 151, "GEWICHT: 0,020 kg", False),
        (197, 190, "Widget Set AB 2051A", True), (197, 205, "u. AB", True), (197, 220, "1000002", False),
        (197, 233, "Spare set AB2051A and AB", False),
        # a title with two number lines is held
        (197, 280, "Twin", True), (197, 292, "1000003", False), (197, 305, "1000004", False),
    ]
    rows, held = bk.rows_from(lines)
    assert rows == [("1000001", "Widget Ring 45 mm - Widget ring complete 45 mm, for drawbar KX 20"),
                    ("1000002", "Widget Set AB 2051A u. AB - Spare set AB2051A and AB")]
    assert held == [{"title": "Twin", "numbers": ["1000003", "1000004"]}]
