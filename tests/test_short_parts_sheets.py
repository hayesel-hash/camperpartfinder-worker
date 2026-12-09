import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
from short_parts_sheets import alde_a_lines, pls_a, ART, BG, DOM, PIC  # noqa: E402
import pymupdf  # noqa: E402


def test_alde_sheet_lines_callouts_and_unnumbered_first_item():
    lines = [
        "1", "8", "Reservdelar till Alde Compact 3030",
        "Utbytespanna för ersättning av t.ex. frostskadade", "pannkroppar.", "Art. nr. 30309099",
        "1. Brännare komplett med tändstift och sensor.", "Art. nr. 3010301",
        "9. Lock på servicelucka.", "Art.nr. 3030012",
        "© Alde International Systems AB",
    ]
    assert alde_a_lines(lines) == [
        ("", "30309099", "Utbytespanna för ersättning av t.ex. frostskadade pannkroppar."),
        ("1", "3010301", "Brännare komplett med tändstift och sensor."),
        ("9", "3030012", "Lock på servicelucka."),
    ]


def test_patterns():
    assert ART.match("Art. nr. 3010301") and ART.match("Art.nr. 3030012") and not ART.match("Art. nr. 3010 301")
    assert BG.match("BG 2331").group(1) == "2331" and not BG.match("BG 70 Z")
    assert DOM.match("4460000044") and not DOM.match("S/O") and not DOM.match("BG2331")


def test_pls_sub_items_and_part_number_header():
    """PLS Heki 3 Plus prints sub-items 9A / 9B / 13A; Heki 2 and Midi Heki Electronic head the column "Dometic Part Number".
    A 9-digit number (446000091) and slash shorthand (4460000240/1/2) are not read as numbers."""
    assert PIC.match("9A") and PIC.match("13") and not PIC.match("540E12") and not PIC.match("S/O")
    doc = pymupdf.open()
    page = doc.new_page()
    lines = ["Heki 3 Plus", "Picture No", "PLS Part No", "Dometic Part Number", "Description",
             "8", "S/O", "4460000154", "Crank Gear", "9A", "540E12", "4460000155", "Seal No Ventilation",
             "12", "S/O", "446000091", "Mounting Trestle", "13A", "BG1256", "4460000146", "Exterior Frame Only",
             "14", "S/O", "4460000240/1/2", "Mounting Trestle Various"]
    for i, t in enumerate(lines):
        page.insert_text((40, 40 + 14 * i), t, fontsize=9)
    assert pls_a(page) == [("8", "4460000154", "Crank Gear"), ("9A", "4460000155", "Seal No Ventilation"),
                           ("13A", "4460000146", "Exterior Frame Only")]


def test_pls_dometic_no_header_and_code_number_on_one_line():
    """PLS Mini Heki Plus sheet (30 Nov 2026): the column is headed "Dometic No", and row 8 prints the seller code and the
    Dometic number on one text line ("DS4460000022 4460000022"); the seller code is never read as a part."""
    doc = pymupdf.open()
    page = doc.new_page()
    lines = ["Pic No", "PLS Part No", "Dometic No", "Description",
             "7", "BG1804", "4460000017", "Interior Frame Complete with Roller blind & Flyscreen",
             "8", "DS4460000022 4460000022", "Mounting Frame - Roof 43-60mm (Special Order)",
             "9", "BG1113", "4460000023", "Spring Clamp for Interior Frame"]
    for i, t in enumerate(lines):
        page.insert_text((40, 40 + 14 * i), t, fontsize=9)
    assert pls_a(page) == [("7", "4460000017", "Interior Frame Complete with Roller blind & Flyscreen"),
                           ("8", "4460000022", "Mounting Frame - Roof 43-60mm (Special Order)"),
                           ("9", "4460000023", "Spring Clamp for Interior Frame")]


def test_pls_mpk_number_shape():
    import importlib.util, pathlib
    spec = importlib.util.spec_from_file_location(
        "sps", pathlib.Path(__file__).resolve().parents[1] / "scripts/aftermarket_pdf/short_parts_sheets.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for n in ("4903.52", "4801.11S", "290.52VB", "4750.22PW", "4903PW150", "8000.4", "420.5RB"):
        assert m.MPK.match(n), n
    for n in ("280.22B / 320.22B /", "S/O", "900091", "420.21B /"):
        assert not m.MPK.match(n), n
    assert m.PIC.match("1a") and m.PIC.match("9A") and not m.PIC.match("100")


def test_seitz_dok_de_header_and_bg_forms_8dec():
    import short_parts_sheets as sps
    assert sps.BG.match("BG 2331") and sps.BG.match("BG1118") and not sps.BG.match("BG0004 ..")
    assert sps.POS.match("3") and sps.POS.match("05")
    assert set(sps.PACK) == {"VEP", "VPE", "VE"}
