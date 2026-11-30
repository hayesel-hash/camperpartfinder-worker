"""timken_cv_crossref.py (E0374 Cross-Reference Guide) and timken_trailer_kits.py (7564 Trailer Wheel Bearing Kits)
on synthetic text shaped like the 30 Nov 2026 Drive copies; numbers copied from the PDFs (E0374 pdf p185, 7564 pdf p656)."""
import os
import sys
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import timken_cv_crossref as tcx  # noqa: E402
import timken_trailer_kits as ttk  # noqa: E402


class FakePage:
    def __init__(self, text):
        self.text = text

    def get_text(self, kind="text"):
        return self.text


class CrossRefPassATest(unittest.TestCase):
    def test_sections_and_pairs(self):
        text = ("CROSS-REFERENCE GUIDE\nCOMMERCIAL VEHICLE BEARINGS - 185\nHYUNDAI... \nSET1016 \n95913-30207\n"
                " IFOR WILLIAMS \nSET49 \nP00002\n18590/18520 \nP0001/P0002\n INFINITI \nHA590126 \n40200-0AR000\n")
        rows = tcx.pass_a(FakePage(text), 185)
        self.assertEqual(rows, [(185, "HYUNDAI", "SET1016", "95913-30207"),
                                (185, "IFOR WILLIAMS", "SET49", "P00002"),
                                (185, "IFOR WILLIAMS", "18590/18520", "P0001/P0002"),
                                (185, "INFINITI", "HA590126", "40200-0AR000")])

    def test_first_section_on_page_without_leading_space(self):
        text = "CROSS-REFERENCE GUIDE\nACURA \nHA590005 \n42200-S7A008\n"
        self.assertEqual(tcx.pass_a(FakePage(text), 167), [(167, "ACURA", "HA590005", "42200-S7A008")])


class TrailerKitTest(unittest.TestCase):
    def test_describe_two_sets(self):
        comps = [("SET6", "1"), ("LM67048 (Cone)", "-"), ("LM67010 (Cup)", "-"), ("SET2", "1"),
                 ("LM11949 (Cone)", "-"), ("LM11910 (Cup)", "-"), ("203013 (Seal)", "1"), ("Cotter Pin", "1"),
                 ("Grease Pack", "1")]
        self.assertEqual(ttk.describe("1-1/4” x 3/4” Tapered Axle", comps),
                         "Trailer Wheel Bearing Kit for 1-1/4” x 3/4” Tapered Axle: SET6 (LM67048 (Cone) / LM67010 (Cup)) "
                         "x 1, SET2 (LM11949 (Cone) / LM11910 (Cup)) x 1, 203013 (Seal) x 1, Cotter Pin x 1, Grease Pack x 1")

    def test_pass_a_kit(self):
        text = "\n".join(["Axle Size", "Timken Kit Number", "Component Description", "Bore", "O.D.", "Width", "Qty",
                          "1”", "Straight Axle", " BT100", "SET14", "2", "L44643 (Cone)", "1.000", "0.580",
                          "L44610 (Cup)", "1.980", "0.420", "203025 (Seal)", "1.218", "1.983", "0.406", "1",
                          "Cotter Pin", "1", "Grease Pack", "1"])
        self.assertEqual(ttk.pass_a(FakePage(text)),
                         [("BT100", "Trailer Wheel Bearing Kit for 1” Straight Axle: SET14 (L44643 (Cone) / L44610 (Cup)) "
                                    "x 2, 203025 (Seal) x 1, Cotter Pin x 1, Grease Pack x 1")])


if __name__ == "__main__":
    unittest.main()
