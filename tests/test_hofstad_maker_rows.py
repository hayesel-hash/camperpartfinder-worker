"""Hofstad light-trailer catalogue reader: maker-named rows only, on synthetic words shaped like the 2024 catalogue
pp 52, 56 and 61 (positions copied from the PDF, 29 Nov 2026)."""
import os, sys, unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import hofstad_maker_rows as h


def W(x0, bottom, text, w=None):
    w = w if w is not None else 4.8 * len(text)
    return (x0, bottom - 10, x0 + w, bottom, text)


def line(bottom, *cells):
    out = []
    for x0, text in cells:
        x = x0
        for t in text.split(" "):
            out.append(W(x, bottom, t)); x += 4.8 * len(t) + 3
    return out


TITLE = line(38, (29, "BREMSESETT"))


class HofstadMakerRowsTest(unittest.TestCase):
    def test_brake_table_rows_and_two_maker_hold(self):
        ws = TITLE + line(660, (38, "Betegnelse"), (329, "Dimensjon"), (461, "Pos"), (502, "Artikkel-Nr."))
        ws += line(690, (38, "KNOTT/ BPW S 2005-5 RASK / 20-2425/1"), (327, "200 x 50 mm"), (513, "1"), (512, "47276"))
        ws += line(722, (38, "AL-KO 2050/2051"), (327, "200 x 50 mm"), (513, "4"), (509, "1213889"))
        ws += line(754, (38, "AL-KO BPW Bremseskosett XL"), (327, "200 x 50 mm"), (513, "6"), (505, "4018192XL"))
        rows, holds = h.read_page(ws, 56)
        self.assertEqual([(r["maker"], r["number"], r["desc"]) for r in rows], [("AL-KO", "1213889", "AL-KO 2050/2051")])
        self.assertEqual(rows[0]["title"], "BREMSESETT")
        self.assertEqual(sorted(x["number"] for x in holds), ["4018192XL", "47276"])

    def test_column_value_is_not_part_of_the_designation(self):
        ws = TITLE + line(456, (38, "Betegnelse"), (368, "Diameter"), (431, "Pos"), (487, "Artikkel-Nr."))
        ws += line(512, (38, "AL-KO Gummibelg 150V, 161S, 161VB, 251S"), (362, "Ø 49/54 mm"), (436, "2"), (495, "366356"))
        rows, _ = h.read_page(ws, 61)
        self.assertEqual(rows[0]["desc"], "AL-KO Gummibelg 150V, 161S, 161VB, 251S")

    def test_fits_tables_and_unbranded_rows_are_skipped(self):
        ws = TITLE + line(239, (38, "Betegnelse"), (219, "Passer til"), (431, "Pos"), (486, "Artikkel-Nr."))
        ws += line(350, (38, "Kompaktlager"), (229, "BPW"), (436, "3"), (482, "02.6450.02.00"))
        ws += line(680, (38, "Passer"), (100, "Sett bestående av"), (461, "Pos"), (502, "Artikkel-Nr."))
        ws += line(770, (48, "AL-KO KLM11749 / 710"), (466, "5"), (510, "299056"))
        rows, holds = h.read_page(ws, 52)
        self.assertEqual(rows, [])
        self.assertEqual(holds, [])


if __name__ == "__main__":
    unittest.main()
