"""Regression tests for seitz_uk_xls_list.read_page (Dometic Seitz UK Excel-exported lists, HEKI_3.xls, 29 Nov ~13:19 run):
one row per baseline with a single word in the PART No. column, item codes written with the letter O ("O5", "1O") dropped,
numbers with the letter O between digits ("55OE23") held, a number with no description held.
Word positions follow the real page 2.6.3 table closely enough to exercise the rules.
"""
import os, sys, unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import seitz_uk_xls_list as s


def w(x0, y, text, h=8):
    return (x0, y - h / 2, x0 + 5.5 * len(text), y + h / 2, text)


def page(extra):
    words = [w(300, 40, "EXTERIOR"), w(350, 40, "FRAME"),
             w(270, 600, "DESCRIPTION"), w(470, 600, "PART"), w(497, 600, "No."), w(570, 600, "PACK"), w(600, 600, "UNIT")]
    return words + extra


class ReadPage(unittest.TestCase):
    def test_rows_and_holds(self):
        words = page([
            w(60, 615, "O1"), w(230, 615, "EXTERIOR"), w(282, 615, "FRAME"), w(475, 615, "BG1256"), w(590, 615, "1"),
            w(60, 630, "15"), w(205, 630, "GEAR"), w(235, 630, "MECHANISM"), w(295, 630, "FOR"), w(318, 630, "HANDLE"),
            w(470, 630, "55OE2001"), w(590, 630, "1"),
            w(60, 645, "4O"), w(190, 645, "MOUNTING"), w(240, 645, "KIT(25-32mm)GREY"), w(472, 645, "ZUB1347"),
            w(585, 645, "1"), w(592, 645, "SET"),
            w(60, 660, "7O"), w(475, 660, "BG9999"),
        ])
        title, rows, held = s.read_page(words)
        self.assertEqual(title, "EXTERIOR FRAME")
        self.assertEqual(rows, [("BG1256", "EXTERIOR FRAME"), ("ZUB1347", "MOUNTING KIT(25-32mm)GREY")])
        whys = sorted(h["why"] for h in held)
        self.assertEqual(whys, ["letter O between digits (O / 0 ambiguous)", "no description on the number's baseline"])

    def test_no_header(self):
        self.assertEqual(s.read_page([w(300, 40, "HEKI"), w(330, 40, "III")]), (None, [], []))


if __name__ == "__main__":
    unittest.main()
