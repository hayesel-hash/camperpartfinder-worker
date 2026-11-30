import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import lilie_product_cards as L  # noqa: E402

# a card at x 172: heading on two lines, rows separated by rules, wrapped "passend fuer" text
HEADS = [(172, 141, 154, "CLASSICSERIE™ WeißGELB"), (172, 152, 165, "Pumpkopf | TW-Zertifiziert")]
RULES = [(169.2, 290.1, 164.8), (169.2, 290.1, 260.9), (169.2, 290.1, 282.6), (169.2, 290.1, 304.3), (169.2, 290.1, 316.3)]


class Cards(unittest.TestCase):
    def test_wrapped_row(self):
        lines = [(172, 262, 272, "# 11401 passend für: LP204(M) + ", True), (172, 272, 282, "LS204(M)", False),
                 (172, 284, 294, "# 11402 passend für: LP209(M), ", True), (172, 294, 303, "LP403(M)", False)]
        rows, held = L.build(lines, HEADS, RULES, 19)
        self.assertEqual(rows, [(19, "11401", "CLASSICSERIE™ WeißGELB Pumpkopf | TW-Zertifiziert - passend für: LP204(M) + LS204(M)"),
                                (19, "11402", "CLASSICSERIE™ WeißGELB Pumpkopf | TW-Zertifiziert - passend für: LP209(M), LP403(M)")])
        self.assertEqual(held, [])

    def test_matrix_row_held(self):
        lines = [(172, 262, 272, "# 74119", True), (200, 262, 272, "18", False), (220, 262, 272, "19", False),
                 (240, 262, 272, "23", False), (260, 262, 272, "3/4", False)]
        rows, held = L.build(lines, HEADS, RULES, 39)
        self.assertEqual(rows, [])
        self.assertEqual(held[0]["reason"], "matrix row (column labels needed)")

    def test_second_number_in_cell_held(self):
        lines = [(172, 262, 272, "# LP4145 12 V", True), (172, 272, 282, "# LP4145M", True)]
        rows, held = L.build(lines, HEADS, RULES, 8)
        self.assertEqual(rows, [])
        self.assertTrue(all(h["reason"] == "several numbers in one cell" for h in held))

    def test_no_heading_held(self):
        lines = [(400, 262, 272, "# 20013", True)]
        rows, held = L.build(lines, HEADS, RULES + [(395, 500, 260.9), (395, 500, 282.6)], 2)
        self.assertEqual(rows, [])
        self.assertEqual(held[0]["reason"], "no card heading")

    def test_inline_reference_kept(self):
        lines = [(172, 262, 272, "# 20026 für #20025,", True)]
        rows, held = L.build(lines, [(172, 141, 154, "Ersatzfilter")], RULES, 26)
        self.assertEqual(rows, [(26, "20026", "Ersatzfilter - für #20025,")])

    def test_spec_bar_heading_held(self):
        lines = [(172, 262, 272, "# LP1009 Pumpe", True)]
        rows, held = L.build(lines, [(172, 141, 154, "12 V / 14,0 l/min / 2,5 bar")], RULES, 12)
        self.assertEqual(rows, [])
        self.assertEqual(held[0]["reason"], "pump spec-bar heading (model name printed elsewhere)")


if __name__ == "__main__":
    unittest.main()
