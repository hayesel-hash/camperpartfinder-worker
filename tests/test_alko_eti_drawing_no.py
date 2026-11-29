"""ETI 811584 (Mammut AMS1, 29 Nov ~13:49 scheduled intake): English ETI sheets may title the number column "Drawing No."
instead of "Part No."; headers() must accept it (word positions as on the real sheet), and a lone "No." without "Part" /
"Drawing" in front of it is still not a header."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import alko_eti_sheet as eti


def w(x0, x1, text, y0=380.86, y1=389.02):
    return (x0, y0, x1, y1, text)


class DrawingNoHeader(unittest.TestCase):
    def test_drawing_no(self):
        words = [w(45.96, 61.03, "Item"), w(74.04, 114.32, "Description"), w(232.08, 261.11, "Drawing"),
                 w(263.15, 274.95, "No.")]
        tabs = eti.headers(words)
        self.assertEqual(len(tabs), 1)
        self.assertAlmostEqual(tabs[0]["desc_x"], 74.04); self.assertAlmostEqual(tabs[0]["hdr_x0"], 263.15)

    def test_lone_no_ignored(self):
        words = [w(45.96, 61.03, "Item"), w(74.04, 114.32, "Description"), w(232.08, 261.11, "Order"),
                 w(263.15, 274.95, "No.")]
        self.assertEqual(eti.headers(words), [])


if __name__ == "__main__":
    unittest.main()
