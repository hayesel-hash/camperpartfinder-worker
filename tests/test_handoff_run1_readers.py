"""Pure-function tests for the 2 Dec 2026 handoff readers (Bradley bracket refs, AL-KO overrun order tables, Gwaza Pop Refs)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import alko_bradley_bracket_refs as brad  # noqa: E402
import alko_overrun_order_tables as ovr  # noqa: E402
import gwaza_pop_refs as gw  # noqa: E402


def test_bradley_pair_regex_keeps_printed_case():
    text = "Part no.: 185013515  (Bradley Kit171) and 185007815 (Bradley V352L)"
    assert [(m[1], m[2]) for m in brad.PAIR.finditer(text)] == [("185013515", "Kit171"), ("185007815", "V352L")]


def test_decode_pua_shifted_map():
    enc = "".join(chr(0xF000 + ord(c) - 4) for c in "AB") + " " + "".join(chr(0xF000 + ord(c) - 8) for c in "ab")
    assert brad.decode_pua(enc) == "AB ab"
    assert brad.decode_pua(chr(0xF000 + ord("5") - 2)) == "5"


def test_overrun_whitespace_and_numbers():
    assert ovr._ws("1 224 999 ") == "1 224 999"
    assert ovr.NUM.match("1 224 999") and ovr.NUM.match("1224999") and not ovr.NUM.match("623")


def test_overrun_table_maps_cells_to_left_header():
    lines = ovr._lines([
        (50, 100, "Order no."), (120, 100, "Type"), (200, 96, "Hitch mounted"),
        (50, 120, "1 224 999"), (122, 120, "V 161S"), (205, 120, "x"),
        (300, 130, "623"),  # drawing dimension between rows
        (50, 140, "1225814"), (122, 140, "V 251S"),
    ])
    rows = ovr._tables(lines, [(50, 80, "SAP: AE KPL V EH09")])
    assert [r["number"] for r in rows] == ["1224999", "1225814"]
    assert rows[0]["cells"] == {"Order no.": "1 224 999", "Type": "V 161S", "Hitch mounted": "x"}
    assert rows[0]["caption"] == "SAP: AE KPL V EH09"


def test_gwaza_split_codes_holds_incomplete_members():
    out = gw.split_codes("KS0825 / 826 / 827")
    assert out[0] == {"code": "KS0825"}
    assert [o["code"] for o in out[1:]] == ["826", "827"] and all("hold" in o for o in out[1:])
    assert gw.split_codes("P05931/BE") == [{"code": "P05931/BE"}]


def test_gwaza_letter_o_kept():
    assert gw.CODE.match("PO140") and gw.split_codes("PO140") == [{"code": "PO140"}]


def test_gwaza_pairs_use_row_bands():
    words = [(70, 100, "2440"), (120, 110, "Pop"), (135, 110, "Ref:"), (160, 110, "PO140."),
             (70, 160, "2441"), (120, 150, "Pop"), (135, 150, "Ref:"), (160, 150, "PO141.")]
    seps = {(40, 90), (40, 130), (40, 190)}
    rows = gw._pairs(sorted(words, key=lambda w: (w[1], w[0])), 59, seps)
    assert [(r["part"], r["raw"]) for r in rows] == [("2440", "PO140"), ("2441", "PO141")]
