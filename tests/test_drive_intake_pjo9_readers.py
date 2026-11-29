"""Regression tests for the readers added or extended by the 29 Nov ~12:49 scheduled Drive intake (session ...PJo9):
- alko_eti_sheet.name_row: one-number rows, base + variant rows (ETI 811269 Pos 15, 811611 Pos 22), holds for footnote marks,
  empty descriptions, text in the number cell and variant text glued onto the base line (ETI 811712 item 1);
- alde_service_parts.section_of: the 2006 Compact 3010 heading form ("6:1" line, then "ARTICLE NUMBERS ON EXPLODED DIAGRAM");
- whale_service_assemblies.rows_from_words: column segments on a two-column page, product heading, wrapped titles held.
Word positions follow the real pages (x0, top, bottom, ... ) closely enough to exercise the rules.
"""
import os, sys, unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import alko_eti_sheet as eti
import alde_service_parts as asp
import whale_service_assemblies as whale


def w(x0, y, text, h=8):
    return (x0, y - h / 2, x0 + 6 * len(text), y + h / 2, text)


class EtiNameRow(unittest.TestCase):
    def test_single(self):
        rows, held = eti.name_row([w(134, 790, "Stoßdämpfer")], [w(481, 790, "1310491")])
        self.assertEqual(rows, [("1310491", "Stoßdämpfer")]); self.assertEqual(held, [])

    def test_base_and_variants(self):
        desc = [w(134, 1109, "Umlenkhebel"), w(200, 1109, "mit"), w(134, 1126, "(Pos.16)"), w(190, 1126, "montiert"),
                w(385, 1150, "iH=90:27"), w(385, 1171, "iH=90:30")]
        rows, held = eti.name_row(desc, [w(481, 1150, "380265"), w(481, 1171, "380285")])
        self.assertEqual(rows, [("380265", "Umlenkhebel mit (Pos.16) montiert - iH=90:27"),
                                ("380285", "Umlenkhebel mit (Pos.16) montiert - iH=90:30")])

    def test_variant_on_base_line_held(self):
        desc = [w(100, 520, "MOUNTABLE"), w(160, 520, "BOWDEN"), w(240, 520, "350"), w(250, 534, "530")]
        rows, held = eti.name_row(desc, [w(330, 520, "247281"), w(330, 534, "247282")])
        self.assertEqual(rows, []); self.assertEqual({h[1] for h in held}, {"variant lines without a separate base line"})

    def test_footnote_and_empty_and_text(self):
        self.assertEqual(eti.name_row([w(100, 10, "WINKEL"), w(150, 10, "RECHTS"), w(200, 10, "**")], [w(300, 10, "1540140")])[0], [])
        self.assertEqual(eti.name_row([], [w(300, 10, "571873")])[1][0][1], "no description printed")
        r, h = eti.name_row([w(100, 10, "Zugöse")], [w(300, 10, "DIN"), w(330, 10, "357419")])
        self.assertEqual(r, []); self.assertEqual(h[0][1], "footnote marker or text in the number cell")
        self.assertEqual(eti.name_row([w(100, 10, "Gehäuse")], [w(300, 10, "Bestellung")]), ([], [(None, "no number in the row", "Bestellung | Gehäuse")]))


class AldeSection(unittest.TestCase):
    def test_2006_heading(self):
        self.assertEqual(asp.section_of(["11", "6:1\t", "ARTICLE NUMBERS ON EXPLODED DIAGRAM (For spare parts, see page 13)"]),
                         "EXPLODED DRAWING")
        self.assertEqual(asp.section_of(["13", "1. 3010 305\t", "8:0\t", "SPARE PARTS"]), "SPARE PARTS")
        self.assertIsNone(asp.section_of(["5", "SPARE PARTS"]))  # no section number line before it
        self.assertEqual(asp.section_of(["4. EXPLODED DRAWING"]), "EXPLODED DRAWING")


def ww(x0, bottom, text, size=8.3):
    return (x0, bottom - size, bottom, size, text, x0 + 0.55 * size * len(text))


class WhaleRows(unittest.TestCase):
    def test_two_columns_and_heading(self):
        words = [ww(208, 120, "Whale", 13.8), ww(254, 120, "Elegance", 13.8), ww(319, 120, "Taps", 13.8),
                 ww(70, 600, "AK3033"), ww(114, 600, "Microswitch"), ww(166, 600, "Kit"),
                 ww(363, 600, "AK3035"), ww(418, 600, "Control"), ww(452, 600, "Knob"),
                 ww(114, 610, "Containing:"), ww(418, 610, "Containing:")]
        rows, held, unread = whale.rows_from_words(words)
        self.assertIn(("AK3033", "Microswitch Kit", "Whale Elegance Taps"), rows)
        self.assertEqual(unread, ["AK3035"])  # right column starting at x 363 is outside both number columns

    def test_wrapped_title_held(self):
        words = [ww(212, 120, "Whale", 13.8), ww(258, 120, "Pump", 13.8),
                 ww(70, 154, "AK5030"), ww(114, 154, "Service"), ww(149, 154, "kit"),
                 ww(114, 164, "parts"), ww(139, 164, "for"), ww(114, 174, "Containing:")]
        rows, held, unread = whale.rows_from_words(words)
        self.assertEqual(rows, []); self.assertEqual(held[0]["reason"], "title may continue on the next line")


if __name__ == "__main__":
    unittest.main()
