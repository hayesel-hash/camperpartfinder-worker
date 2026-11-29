"""Norcold 2023 lists (N3104/N3141/N3150 635992, N4104/N4141/N4150 640323): layout details added 29 Nov 2026.

- every table cell draws its own vertical rules, so no single segment crosses the header row bottom: collinear touching
  segments are joined (merge_v) before the column boundaries are read;
- the "NO LONGER AVAILABLE" legend text sits ~5 pt below the centre of its grey box (line_right tol=7 fallback);
- door assemblies are printed as 9 digits + a letter (690152107R): they open a row in both passes but are held.
"""
import os, sys, unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import norcold_parts_list as n


class Norcold2023(unittest.TestCase):
    def test_merge_vertical_segments(self):
        segs = [(52.9, 342.4, 366.4), (52.9, 366.4, 381.4), (52.9, 381.4, 405.0), (142.1, 342.4, 366.4), (300.0, 500.0, 520.0)]
        merged = n.merge_v(segs)
        self.assertIn((52.9, 342.4, 405.0), merged)
        self.assertIn((142.1, 342.4, 366.4), merged)
        for s in segs:  # originals kept
            self.assertIn(s, merged)
        # gaps over 1 pt stay separate
        self.assertNotIn((300.0, 342.4, 520.0), n.merge_v([(300.0, 342.4, 366.4), (300.0, 500.0, 520.0)]))

    def test_legend_offset(self):
        W = [(151.1, 682.1, 163.1, 693.5, "NO"), (165.4, 682.1, 199.6, 693.5, "LONGER"), (201.5, 682.1, 246.1, 693.5, "AVAILABLE")]
        yc = (670.9 + 694.5) / 2
        self.assertEqual(n.line_right(W, 142.1, yc), "")
        self.assertEqual(n.line_right(W, 142.1, yc, tol=7), "NO LONGER AVAILABLE")

    def test_door_assembly_numbers(self):
        self.assertTrue(n.NUM.match("690152107R"))
        self.assertTrue(n.LONGNUM.match("690152107R"))
        self.assertFalse(n.LONGNUM.match("69087027"))
        self.assertEqual(n.NUM.match("69087027").group(1), "69087027")


if __name__ == "__main__":
    unittest.main()
