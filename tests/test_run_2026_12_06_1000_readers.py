"""Reader changed by the 6 Dec 2026 10:00 scheduled intake (michael-claude-2026-12-06-1000).

- alko_eti_sheet._drop_spacer: ETI 811043 - below the last used row of the right-hand table the double vertical rule
  stops, so pdfplumber gives an EMPTY row one wide description cell (spacer + Bezeichnung) and no cell 2.  Such a row is
  accepted only when it holds no word at all; a wide cell with a word, or a wide cell with cell 2 present, still leaves
  the table unchanged.  Cell geometry as on the real sheet (right-hand half, x 432-796)."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import alko_eti_sheet as eti


class DropSpacerEmptyRow(unittest.TestCase):
    hdr = [(432.0, 539.0, 480.0, 554.0), (480.0, 539.0, 709.0, 554.0), None, (709.0, 539.0, 796.0, 554.0)]
    body = [(432.0, 554.0, 480.0, 569.0), (480.0, 554.0, 485.0, 569.0), (485.0, 554.0, 709.0, 569.0),
            (709.0, 554.0, 796.0, 569.0)]
    empty = [(432.0, 889.4, 480.0, 904.7), (479.9, 889.4, 709.3, 904.7), None, (709.3, 889.4, 796.0, 904.7)]
    words = [(436.0, 556.0, 447.0, 566.0, "16"), (490.0, 556.0, 560.0, 566.0, "Schmiernippel"),
             (740.0, 555.0, 770.0, 565.0, "700203")]

    def rows(self, last=None):
        return [eti._Row(self.hdr), eti._Row(self.body), eti._Row(last or self.empty)]

    def test_empty_wide_row_is_kept_as_description_cell(self):
        out = eti._drop_spacer(self.rows(), self.words)
        self.assertEqual([len(r.cells) for r in out], [3, 3, 3])
        self.assertEqual(out[1].cells[1], (480.0, 554.0, 709.0, 569.0))
        self.assertEqual(out[2].cells[1], (479.9, 889.4, 709.3, 904.7))

    def test_wide_row_with_a_word_keeps_table_unchanged(self):
        rows = self.rows()
        w = self.words + [(600.0, 892.0, 640.0, 900.0, "Buchse")]
        self.assertIs(eti._drop_spacer(rows, w), rows)

    def test_wide_row_with_cell_two_keeps_table_unchanged(self):
        last = [self.empty[0], (479.9, 889.4, 520.0, 904.7), (520.0, 889.4, 709.3, 904.7), self.empty[3]]
        rows = self.rows(last)
        self.assertIs(eti._drop_spacer(rows, self.words), rows)


if __name__ == "__main__":
    unittest.main()
