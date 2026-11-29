"""Tests for the two Atwood 2007 manual readers added by the 29 Nov 04:49 scheduled Drive intake:
- atwood_matrix_parts.py (ITEM | DESCRIPTION | one column per model, e.g. split pp 001-093 page 67): cell glyphs by font
  (small OBS, Wingdings "a" = while supplies last, ZapfDingbats ❖ dropped), continuation rows, model labels;
- atwood_dropin_reference.py (Drop-in Cooktops PART REFERENCE, page 83): heading prefix for position-only names,
  marks / quantities to rotated columns, second number on a line held.
29 Nov ~12:00 additions: printed order quantities "(2)" and NA cells in the matrix (pages 75 / 79); Wedgewood "Range &
Cooktops PART REFERENCE" pages 76-78 (no Item column, "No longer available (use N)" across the grid, ❖ = NLA).
Tokens are synthetic but use the page's real positions and fonts (Larry's Drive, 29 Nov 2026)."""
import os, sys, unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import atwood_matrix_parts as amp
import atwood_dropin_reference as adr

H = "Helvetica-Condensed"


def tok(text, x0, bottom, font=H, w=None):
    w = w if w is not None else 4.3 * len(text)
    return {"text": text, "x0": x0, "x1": x0 + w, "top": bottom - 8, "bottom": bottom, "font": font, "size": 8.5}


def p67_tokens():
    t = [tok("ATWOOD - Oven & Slide-In Cooktop Parts Identification", 100, 50)]
    t += [tok("ITEM", 62, 80), tok("DESCRIPTION", 90, 80)]
    cols = [266, 306, 342]
    for x, lab in zip(cols, ["RA-1732", "RA-1731", "RA-1730"]):
        t.append(tok(lab, x - 2, 80))
    # 1 Grate - BLACK (2) ❖ | 57190 53443 53443
    t += [tok("1", 73, 100), tok("Grate", 90, 100), tok("-", 113, 100), tok("BLACK", 118, 100),
          tok("(2)", 145, 100), tok("❖", 160, 100, "ZapfDingbats")]
    t += [tok("57190", 266, 100, w=21.3), tok("53443", 306, 100, w=21.3), tok("53443", 342, 100, w=21.3)]
    # 4 Range Top Assy - WHITE | 57114 52634 OBS 52634 OBS
    t += [tok("4", 73, 110), tok("Range", 90, 110), tok("Top", 113, 110), tok("Assy", 128, 110), tok("-", 146, 110),
          tok("WHITE", 151, 110)]
    t += [tok("57114", 266, 110, w=21.3), tok("52634", 300, 110, w=21.3), tok("OBS", 321.3, 110, w=12),
          tok("52634", 336, 110, w=21.3), tok("OBS", 357.3, 110, w=12)]
    # continuation row without item, while-supplies-last glyph
    t += [tok("Burner", 90, 120), tok("Knob", 120, 120), tok("56325", 306, 120, w=21.3), tok("a", 327.4, 120, "Wingdings", 6)]
    t += [tok("N/S Not shown in illustration", 60, 200)]
    return t


class MatrixReader(unittest.TestCase):
    def test_rows_and_glyphs(self):
        r = amp.read_page(p67_tokens(), 67)
        got = {(x["item"], x["number"], x["desc"], tuple(x["notes"]), tuple(x["models"])) for x in r["rows"]}
        self.assertIn(("1", "57190", "Grate - BLACK (2)", (), ("RA-1732",)), got)
        self.assertIn(("1", "53443", "Grate - BLACK (2)", (), ("RA-1731", "RA-1730")), got)
        self.assertIn(("4", "52634", "Range Top Assy - WHITE", ("obsolete",), ("RA-1731", "RA-1730")), got)
        self.assertIn(("4", "56325", "Burner Knob", ("while supplies last",), ("RA-1731",)), got)
        self.assertEqual(r["held"], [])

    def test_number_inside_description_is_held(self):
        t = p67_tokens() + [tok("DOOR", 90, 130), tok("NLA", 120, 130), tok("USE", 140, 130), tok("51581", 158, 130, w=21.3),
                            tok("51885", 266, 130, w=21.3)]
        r = amp.read_page(t, 71)
        self.assertTrue(any("51885" in h["line"] for h in r["held"]))
        self.assertNotIn("51885", {x["number"] for x in r["rows"]})


class MatrixQuantities(unittest.TestCase):
    def test_quantity_after_number_and_na_cell(self):
        # positions and fonts of the real page 79 (DV 20 / DV 30 table)
        R, B = "HelveticaNeue-Roman", "Helvetica-Condensed-Bold"
        t = [tok("ITEM", 201.7, 347.5, B, 10.8), tok("DESCRIPTION", 246.3, 347.5, B, 29.7),
             tok("DV", 317.1, 347.5, B, 6.1), tok("20", 323.2, 347.6, B, 6.0), tok("DV", 369.1, 347.5, B, 6.1),
             tok("30", 375.2, 347.6, B, 6.0)]
        t += [tok("1", 207.9, 359.7, R, 4.5), tok("Round", 228.1, 359.7, R, 23.7), tok("Grate", 254.3, 359.7, R, 19.8),
              tok("56378", 314.1, 359.7, R, 22.3), tok("56378", 364.6, 359.7, R, 22.3), tok("(2)", 389.3, 359.7, R, 8.6)]
        t += [tok("3", 207.9, 383.3, R, 4.4), tok("Burner", 228.1, 383.3, R, 24.1), tok("Knob", 254.7, 383.3, R, 19.1),
              tok("56380", 314.1, 383.3, R, 22.2), tok("(2)", 338.8, 383.3, R, 8.6), tok("56380", 364.6, 383.3, R, 22.2),
              tok(")3)", 389.3, 383.3, R, 8.6)]
        t += [tok("8", 207.7, 465.6, R, 4.5), tok("Left", 227.9, 465.6, R, 13.7), tok("Rear", 244.0, 465.6, R, 16.7),
              tok("Burner", 263.2, 465.6, R, 24.1), tok("NA", 313.9, 465.6, R, 11.0), tok("56481", 364.4, 465.6, R, 22.3)]
        r = amp.read_page(t, 79)
        got = {(x["number"], x["desc"], tuple(x["models"])) for x in r["rows"]}
        self.assertIn(("56378", "Round Grate", ("DV 20", "DV 30")), got)
        self.assertIn(("56380", "Burner Knob", ("DV 20", "DV 30")), got)
        self.assertIn(("56481", "Left Rear Burner", ("DV 30",)), got)
        self.assertEqual(r["held"], [])


class WedgewoodPartReference(unittest.TestCase):
    COLS = [(275.0, "R-1730"), (301.0, "R-1735"), (328.0, "R-1736")]

    def test_no_item_page(self):
        B, K = "Helvetica-Condensed-Bold", "Helvetica-Condensed-Black"
        t = [tok("PART", 57, 77, K), tok("REFERENCE", 94, 77, K)]
        t += [tok("R-1730", 270, 110), tok("R-1735", 297, 110), tok("R-1736", 323, 110)]  # rotated labels
        t += [tok("Burner", 67, 132, K), tok("Valves", 94, 132, K)]
        t += [tok("51096", 87, 144, B, 21), tok("valve", 114, 144), tok("No", 280, 144, B), tok("longer", 293, 144, B),
              tok("available", 319, 144, B)]
        t += [tok("53050", 87, 157, B, 21), tok("Top", 114, 157), tok("(2)", 130, 157), tok("No", 280, 157, B),
              tok("longer", 293, 157, B), tok("available", 319, 157, B), tok("(use", 358, 157, B), tok("56271)", 376, 157, B)]
        t += [tok("52279", 87, 170, B, 21), tok("Piezo", 114, 170), tok("Button", 138, 170), tok("\x99", 165, 170, "Wingdings", 6),
              tok("\x99", 299, 170, "Wingdings", 6), tok("\x99", 325, 170, "Wingdings", 6)]
        t += [tok("53526", 87, 183, B, 21), tok("Bottom", 114, 183), tok("a", 150, 183, "Wingdings", 6),
              tok("a", 273, 183, "Wingdings", 6), tok("a", 299, 183, "Wingdings", 6)]
        r = adr.read_page(t, self.COLS, 76, y_start=112.0)
        got = {x["number"]: (x["desc"], tuple(x["models"])) for x in r["rows"]}
        self.assertEqual(got["51096"], ("Burner Valves: valve - No longer available", ()))
        self.assertEqual(got["53050"], ("Burner Valves: Top (2) - No longer available (use 56271)", ()))
        self.assertEqual(got["52279"], ("Piezo Button - No longer available", ("R-1735", "R-1736")))
        self.assertEqual(got["53526"], ("Bottom (while supplies last)", ("R-1730", "R-1735")))
        self.assertEqual(r["held"], [])


class DropInReader(unittest.TestCase):
    COLS = [(353.0, "D-21 / D-26"), (380.0, "D-26SV"), (406.0, "D-26SG")]

    def tokens(self):
        B = "Helvetica-Condensed-Bold"
        K = "Helvetica-Condensed-Black"
        t = [tok("Item", 63, 100, K), tok("Grates", 92, 100, K)]
        t += [tok("2", 62, 112), tok("53304", 87, 112, B, 21), tok("Designer", 114, 112), tok("Grate", 150, 112)]
        t += [tok("✗", 350, 112, "ZapfDingbats", 6), tok("✗✗", 377, 112, "ZapfDingbats", 6)]
        t += [tok("Valve", 90, 124, K), tok("Tube", 113, 124, K), tok("Assembly", 133, 124, K)]
        t += [tok("33A", 62, 136), tok("56309", 87, 136, B, 21), tok("Left", 114, 136), tok("front", 132, 136),
              tok("(", 401, 136, w=2), tok("2", 403, 136, w=4), tok(")", 407, 136, w=2)]
        t += [tok("17", 62, 148), tok("56350", 87, 148, B, 21), tok("Black", 114, 148), tok("label", 136, 148),
              tok("56348", 170, 148, B, 21), tok("White", 196, 148), tok("label", 220, 148)]
        return t

    def test_rows(self):
        r = adr.read_page(self.tokens(), self.COLS, 83)
        got = {(x["number"], x["desc"], tuple(x["models"])) for x in r["rows"]}
        self.assertIn(("53304", "Designer Grate", ("D-21 / D-26", "D-26SV")), got)
        self.assertIn(("56309", "Valve Tube Assembly: Left front", ("D-26SG",)), got)
        self.assertEqual([h["number"] for h in r["held"]], ["56350"])


if __name__ == "__main__":
    unittest.main()
