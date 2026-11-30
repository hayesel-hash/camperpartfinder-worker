"""ETI 811544 (Kötz 2012 Excel sheet, 30 Nov ~05:55 scheduled intake): the header row prints "Pos." and "Material-Nr." only; the
description column's header cell is empty.  headers() accepts it only when nothing is printed between the two header words.
Word boxes as on the real sheet (pymupdf words)."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import alko_eti_sheet as eti


class EmptyDescHeader(unittest.TestCase):
    def test_empty_description_header_cell(self):
        words = [(44.28, 413.86, 58.77, 421.49, "Pos."), (267.53, 413.86, 305.40, 421.49, "Material-Nr.")]
        tabs = eti.headers(words)
        self.assertEqual(len(tabs), 1)
        self.assertIsNone(tabs[0]["desc_x"])

    def test_other_header_word_between_is_not_accepted(self):
        words = [(44.28, 413.86, 58.77, 421.49, "Pos."), (120.0, 413.86, 150.0, 421.49, "Menge"),
                 (267.53, 413.86, 305.40, 421.49, "Material-Nr.")]
        self.assertEqual(eti.headers(words), [])

    def test_normal_header_unchanged(self):
        words = [(45.84, 381.31, 61.75, 389.74, "Pos."), (74.88, 381.31, 121.71, 389.74, "Bezeichnung"),
                 (234.89, 381.31, 276.67, 389.74, "Material-Nr.")]
        tabs = eti.headers(words)
        self.assertEqual(len(tabs), 1)
        self.assertAlmostEqual(tabs[0]["desc_x"], 74.88)


if __name__ == "__main__":
    unittest.main()
