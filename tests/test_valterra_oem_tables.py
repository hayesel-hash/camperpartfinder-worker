"""Synthetic tests for valterra_oem_tables.py (invented numbers, no maker content)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import valterra_oem_tables as vot  # noqa: E402


def w(x, y, text, width=None):
    """A word box (x0, x1, top, bottom, text) on baseline y."""
    return (x, x + (width or 6 * len(text)), y - 10, y, text)


def row(y, num, desc, qty, price, part_x=160, desc_x=230, label=None):
    out = [w(part_x, y, num)]
    x = desc_x
    for t in desc.split():
        out.append(w(x, y, t))
        x += 6 * len(t) + 4
    out += [w(490, y, qty), w(532, y, price)]
    if label:
        out.append(w(label[0], y, label[1]))
    return out


def header(y):
    return [w(474, y, "Ctn."), w(494, y, "Qty."), w(534, y, "Retail")]


def test_rows_labels_wraps_and_headings():
    words = header(200)
    words += row(215, "ZX100", "Test Valve, 3in Hub", "8", "$61.16", label=(79, "ZX900"))
    words += row(230, "ZX101", "Test Valve, 3in Hub x Spigot", "8", "$66.36", label=(600, "ZX101"))
    words += row(245, "ZX102A-8", "Long Test Valve, 3in Hub x 1in Hub x", "4", "$60.61")
    words += [w(230, 257, "Spigot"), w(270, 257, "Outlet")]
    heads = vot.join_heads([(150, 160, "3in Test Valve"), (172, 160, "Assemblies w/Cap")])
    rows = vot.tables(words, heads)
    assert rows[0] == ("ZX100", "3in Test Valve Assemblies w/Cap", "Test Valve, 3in Hub")
    assert rows[1][0] == "ZX101"
    assert rows[2] == ("ZX102A-8", "3in Test Valve Assemblies w/Cap",
                       "Long Test Valve, 3in Hub x 1in Hub x Spigot Outlet")


def test_label_left_of_single_row_is_not_the_part():
    words = header(200) + row(215, "ZW01-5300BU", "1/2in x 25ft Test Hose, Bulk", "10", "$22.87",
                              label=(76, "ZW01-5300BU"))
    rows = vot.tables(words, [(150, 160, "Test Hose")])
    assert rows == [("ZW01-5300BU", "Test Hose", "1/2in x 25ft Test Hose, Bulk")]


def test_split_price_and_spread_halves():
    left = header(200) + row(215, "ZP100", "Left Item, Chrome", "6", "154.48")
    right = [(x0 + 612, x1 + 612, t, b, s) for x0, x1, t, b, s in header(200) + row(215, "ZP200", "Right Item", "6", "$9.99")]
    heads = [(150, 160, "Left Heading"), (150, 772, "Right Heading")]
    rows = vot.halves(1224, left + right, heads)
    assert ("ZP100", "Left Heading", "Left Item, Chrome") in rows
    assert ("ZP200", "Right Heading", "Right Item") in rows


def test_heading_join_skips_other_half_and_clean():
    heads = vot.join_heads([(543, 653, "Kit, 16in Dually"), (562, 160, "Other Half"), (564, 653, "Wheels")])
    assert (564, 653, "Kit, 16in Dually Wheels") in heads
    assert vot.clean("Alumi­ num Wheels") == "Aluminum Wheels"
    assert vot.key(("Z1", "H", "Alumi- num")) == vot.key(("Z1", "H", "Aluminum"))
    assert vot.PN.match("E40A-8") and vot.PN.match("A10-2150BKBU") and not vot.PN.match("Waste")


def test_undated_edition_ctn_qty_header_without_retail():
    # undated RV aftermarket / OEM editions: header "Ctn. Qty." only; the row closes at the carton quantity
    words = [w(350, 200, "Ctn."), w(376, 200, "Qty.")]
    for y, num, desc, qty in ((215, "QX200", "Test Elbow, 90 deg, 3in Hose", "20"),
                              (230, "QX200BK", "Test Elbow, Black, Bulk", "25")):
        words.append(w(36, y, num))
        x = 91
        for t in desc.split():
            words.append(w(x, y, t))
            x += 6 * len(t) + 4
        words.append(w(359, y, qty))
    words.append(w(440, 228, "QX200"))  # photo label right of the table
    rows = vot.tables(words, [(180, 36, "Test Inlet Fittings")])
    assert rows == [("QX200", "Test Inlet Fittings", "Test Elbow, 90 deg, 3in Hose"),
                    ("QX200BK", "Test Inlet Fittings", "Test Elbow, Black, Bulk")]


def test_heading_fonts_and_marks():
    assert vot.head_font("Helvetica-Black", 16.0, True)
    assert not vot.head_font("Helvetica-Black", 20.0, False)  # white page band
    assert vot.head_font("ABCDEF+Calibri-Bold", 18.0, True)
    assert not vot.head_font("Helvetica-Condensed-Bold", 16.0, True)
    assert vot.coloured((1.0, 0.9, 0.1, 0.0)) and not vot.coloured((0.0, 0.0, 0.0, 0.0))
    assert vot.key(("QX1", "Test", "Slunky® Hose")) == vot.key(("QX1", "Test", "Slunky Hose"))
