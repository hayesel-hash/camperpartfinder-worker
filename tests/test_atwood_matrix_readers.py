"""Tests for the two Atwood 2007 manual readers added by the 29 Nov 04:49 scheduled Drive intake:
- atwood_matrix_parts.py (ITEM | DESCRIPTION | one column per model, e.g. split pp 001-093 page 67): cell glyphs by font
  (small OBS, Wingdings "a" = while supplies last, ZapfDingbats ❖ dropped), continuation rows, model labels;
- atwood_dropin_reference.py (Drop-in Cooktops PART REFERENCE, page 83): heading prefix for position-only names,
  marks / quantities to rotated columns, second number on a line held.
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
