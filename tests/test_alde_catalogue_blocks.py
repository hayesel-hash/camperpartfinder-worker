"""Alde "Products & Spare parts" catalogue reader: block logic on synthetic lines shaped like PDF p21 / p10.

Positions and wording copied from the No 25 catalogue (Drive, Michael's folder, 29 Nov 2026); no page geometry fixture
is needed because both passes reduce to the same line dicts before blocks() runs.
"""
import os, sys, unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import alde_catalogue_blocks as a


def L(x0, top, text, size=8.0, font="GothamNarrow-Book", small=False):
    bottom = top + 9
    return {"x0": x0, "top": top, "bottom": bottom, "text": text, "font": font, "size": size, "small": small,
            "kind": a.kind_of(text, font, size, top, 842)}


H = lambda x0, top, text: L(x0, top, text, 9.5, "GothamNarrow-Medium")


class AldeCatalogueBlocksTest(unittest.TestCase):
    def test_number_shapes(self):
        m = a.PART.match("Part no. 1900 875 L= 60 mm.")
        self.assertEqual((m.group(1), m.group(2)), ("1900 875", "L= 60 mm."))
        m = a.PART.match("Part no. 4070120 1 lt. 12 pcs/pack.")  # quantity after the number is not part of it
        self.assertEqual((m.group(1), m.group(2)), ("4070120", "1 lt. 12 pcs/pack."))
        m = a.PART.match("Part no. 3000440 700 × 200 mm.")
        self.assertEqual(m.group(1), "3000440")
        self.assertEqual(a.PART.match("Part no. 3020140.").group(1), "3020140")

    def test_blocks_names_and_holds(self):
        lines = [
            L(57, 14, "Assembly parts", 13.0, "GothamRounded-Medium"),
            H(306, 61, "Pipe bend"), L(306, 74, "Pipe bend 90° in aluminum. Ø 22 mm."),
            L(306, 86, "Part no. 1900164 L= 100 mm."), L(306, 96, "Part no. 1900165 L= 500 mm."),
            H(57, 180, "T-pipe"), L(57, 194, "T-pipe in galvanised steel pipe. Ø 22 mm."),
            L(57, 205, "Part no. 1900148"), L(57, 215, "Part no. 1900248"),  # qualifiers missing -> same name -> held
            H(57, 334, "Drain cock"), L(57, 348, "Drain cock / ” R in brass.", small=True), L(57, 360, "Part no. 1900191"),
            H(57, 493, "Sensor for LPG changeover"), L(57, 507, "Indicates whether the LPG cylinders are ready for use."),
            L(57, 519, "Part no. 50020-00586"),
            L(340, 600, "Part no. 30209090 Basic model"),  # no heading in its column
        ]
        titles = a.page_titles(lines, 1191, "")
        rows, held = a.blocks(lines, 1191, titles)
        self.assertIn(("1900164", "Pipe bend 90° in aluminum. Ø 22 mm. - L= 100 mm. (Assembly parts)", "Assembly parts"), rows)
        reasons = {h["number"]: h["reason"] for h in held}
        self.assertEqual(reasons["1900148"], "two numbers of one block with the same name")
        self.assertEqual(reasons["1900191"], "fraction glyphs in the line or description")
        self.assertEqual(reasons["50020-00586"], "not Alde's 7-digit number shape")
        self.assertEqual(reasons["30209090"], "no heading above the number in its column")
        self.assertEqual(len(rows), 2)

    def test_inch_fractions(self):
        self.assertEqual(a.frac("Drain cock 1 / 4 ” R in brass."), "Drain cock 1/4” R in brass.")  # pdfplumber word order
        self.assertEqual(a.frac("Drain cock 1/4” R in brass."), "Drain cock 1/4” R in brass.")  # pymupdf span order
        self.assertTrue(a.fraction_ok(["1", "/", "4"], "Drain cock 1/4” R in brass."))
        self.assertFalse(a.fraction_ok(["/", "1", "4"], "Drain cock / 1 4 ” R in brass."))  # slash read first: held
        self.assertFalse(a.fraction_ok(["60"], "Pipe bend 60"))  # a drawing label is never part of a line

    def test_fraction_words_by_geometry(self):
        w = lambda t, x0, x1, top, bottom: {"text": t, "x0": x0, "x1": x1, "top": top, "bottom": bottom, "size": 4.6, "font": "B"}
        # PDF p13 "1/4” R female": the slash (7.6 pt) starts left of the raised numerator
        sm = [w("/", 178.6, 182.0, 348, 357), w("1", 179.0, 181.0, 348, 354), w("4", 182.5, 185.0, 351, 356)]
        out = a.fraction_words(sm)
        self.assertEqual([x["text"] for x in out], ["1/4"])
        self.assertEqual(a.frac("tap " + out[0]["text"] + " ” R female."), "tap 1/4” R female.")
        lone = [w("60", 431, 438, 593, 601)]  # a drawing label stays as it is
        self.assertEqual(a.fraction_words(lone), lone)

    def test_short_desc(self):
        self.assertEqual(a.short_desc("Rubber hose", "Rubber hose EPDM 21,4 x 4,3 mm."), "Rubber hose EPDM 21,4 x 4,3 mm.")
        self.assertEqual(a.short_desc("Load monitor", "Used to limit power consumption of the vehicle. Reduces the output of the "
                                                      "electric element in stages if the load is too high."),
                         "Load monitor: Used to limit power consumption of the vehicle.")


if __name__ == "__main__":
    unittest.main()
