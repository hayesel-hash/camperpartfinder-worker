"""alko_bpw_stacked_pairs.py on synthetic word boxes shaped like the AL-KO / BPW supplement (2018) braked-axle tables, printed
p56 (two-line cells: AL-KO Bestell-Nr. above the BPW Referenz-Nr.) and the p113 brake-rod table; numbers copied from the PDF."""
import os
import sys
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import alko_bpw_stacked_pairs as sp  # noqa: E402


def cell(x, top, b, r):
    return [(x, top, x + 30, top + 10, b), (x, top + 10, x + 48, top + 20, r)]


class StackedCellsTest(unittest.TestCase):
    def test_six_cells_on_one_axle_row(self):
        # printed p56 row "1600": six wheel-connection columns, dimensions on the Referenz-Nr. baseline
        words = []
        for x, b, r in ((45, "4012867", "46.21.379.603"), (102, "4021033", "46.21.379.623"), (159, "4012893", "46.21.379.643"),
                        (215, "4012904", "46.21.379.663"), (272, "4020184", "46.21.379.683"), (329, "4012926", "46.21.379.703")):
            words += cell(x, 595, b, r)
        words += [(386, 605, 402, 615, "1600"), (411, 605, 427, 615, "1540")]
        got = [(b[4], r[4]) for b, r in sp.stacked(words)]
        self.assertEqual(len(got), 6)
        self.assertIn(("4012893", "46.21.379.643"), got)

    def test_same_baseline_pair_is_left_to_the_other_reader(self):
        # printed p22 shape: Bestell-Nr. and Referenz-Nr. on one line -> not a stacked cell
        words = [(141.7, 464.3, 169.7, 472.3, "4021617"), (189.9, 464.3, 235.9, 472.3, "47.23.403.010"),
                 (189.9, 450.0, 217.9, 458.0, "4021618")]
        self.assertEqual(sp.stacked(words), [])

    def test_offset_or_far_number_is_not_a_cell(self):
        words = [(45, 595, 75, 605, "4012867"), (60, 605, 108, 615, "46.21.379.603"),   # 15 pt to the right
                 (159, 560, 189, 570, "4012893"), (159, 605, 207, 615, "46.21.379.643")]  # 45 pt above
        self.assertEqual(sp.stacked(words), [])

    def test_axle_attribute_shape(self):
        self.assertTrue(sp.AXLE_ATTR.match("gemäß Radanschluss CB 1054 | 4/ø100/60°"))
        self.assertTrue(sp.AXLE_ATTR.match("gemäß Radanschluss DB 1505 | 5/ø112/R12"))
        self.assertIsNone(sp.AXLE_ATTR.match("G"))  # a dimension column letter (printed p51) is not a column attribute

    def test_header_label_typo(self):
        # printed p76 first column prints "Bestell-Nr/." - same label, both header kinds must still be found
        self.assertTrue(sp.START.match("Bestell-Nr/."))
        self.assertTrue(sp.START.match("Bestell-Nr./"))
        self.assertTrue(sp.START.match("Referenz-Nr."))
        self.assertEqual(sp.START.sub("", "Bestell-Nr./"), "")

    def test_wide_one_line_pair(self):
        # printed p68: "4013994 46.37.373.100 1500 ..." - the Referenz-Nr. ~100 pt right of the Bestell-Nr.
        words = [(45, 664, 75, 672, "4013994"), (130, 664, 178, 672, "46.37.373.100"), (214, 664, 230, 672, "1500")]
        self.assertEqual([(b[4], r[4]) for b, r in sp.wide_pairs(words)], [("4013994", "46.37.373.100")])

    def test_dash_cell_breaks_a_wide_pair(self):
        # printed p116 row "Ø 90 Ø 70 1 – – – 05.803.11.46.0": no AL-KO number for that reference
        words = [(212, 300, 230, 308, "4021555"), (300, 300, 348, 308, "05.803.11.32.0"),
                 (388, 314, 392, 322, "–"), (473, 314, 521, 322, "05.803.11.46.0")]
        self.assertEqual([(b[4], r[4]) for b, r in sp.wide_pairs(words)], [("4021555", "05.803.11.32.0")])

    def test_fl_range_shape(self):
        self.assertTrue(sp.FL.match("1400-1500"))
        self.assertIsNone(sp.FL.match("05.803.18.40.0"))


if __name__ == "__main__":
    unittest.main()
