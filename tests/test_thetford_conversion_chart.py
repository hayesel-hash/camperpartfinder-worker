"""Thetford refrigerator "Conversion overview" chart (29 Nov ~14:19 scheduled intake): a row's brand comes only from a
label printed in its own installed-model cell ("Dometic model"); a row printed under it without a label gets no brand;
cell lines are joined as separate models; the replacement cell spans the group."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import thetford_conversion_chart as tc


def w(x0, y0, text, width=None):
    width = width or 6 * len(text)
    return (x0, y0, x0 + width, y0 + 9, text)


class ConversionChart(unittest.TestCase):
    def setUp(self):
        self.words = [
            w(40, 100, "INSTALLED"), w(100, 100, "MODEL"), w(370, 100, "REPLACEMENT"), w(450, 100, "MODEL"),
            w(160, 115, "Depth"), w(200, 115, "Door"), w(370, 115, "Model"), w(420, 115, "Display"),
            w(42, 135, "N145"), w(70, 135, "6E"),
            w(42, 160, "Dometic"), w(90, 160, "model"), w(42, 170, "RM"), w(60, 170, "6501"), w(90, 170, "/"),
            w(100, 170, "RM"), w(118, 170, "6505"), w(160, 170, "545"), w(180, 170, "mm"),
            w(42, 195, "RM"), w(60, 195, "7601"), w(85, 195, "L"),
            w(372, 165, "N4145-E+"), w(372, 175, "N4145-A"), w(422, 170, "LED"),
        ]
        self.hsegs = [(150, 36, 300), (185, 36, 300), (210, 36, 300)]

    def test_rows(self):
        rows = tc._read(self.words, self.hsegs, [], 1190)  # A3 landscape: two tables side by side
        by = {r["installed"]: r for r in rows}
        self.assertEqual(by["RM 6501 / RM 6505"]["brand"], "Dometic")
        self.assertEqual(by["RM 6501 / RM 6505"]["brand_basis"], "label:Dometic model")
        self.assertIsNone(by["RM 7601 L"]["brand"])
        self.assertIsNone(by["N145 6E"]["brand"])
        self.assertEqual(by["RM 6501 / RM 6505"]["replacement"], "N4145-E+ N4145-A")
        self.assertEqual(by["RM 6501 / RM 6505"]["installed_specs"], "545 mm")

    def test_join(self):
        self.assertEqual(tc._join(["RM 6270 / RM 6271 /", "RM 7270"]), "RM 6270 / RM 6271 / RM 7270")
        self.assertEqual(tc._join(["RM 7545 L", "RMS 10.5XS / RMS 10.5XT"]), "RM 7545 L / RMS 10.5XS / RMS 10.5XT")


if __name__ == "__main__":
    unittest.main()
