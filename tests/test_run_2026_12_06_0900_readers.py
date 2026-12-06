"""Readers changed by the 6 Dec 2026 09:00 scheduled intake (michael-claude-2026-12-06-0900).

- alko_eti_sheet._drop_spacer: ETI 811069 - pdfplumber returns each table half as Pos | 4 pt spacer | Bezeichnung |
  Material-Nr., the header's description cell spanning spacer + Bezeichnung.  Cell geometry as on the real sheet.
- webasto_five_language_list.read_page: Webasto 70972F (Thermo 90) - English over Italian in one column; remarks and
  cross-references hold a row.  Word boxes as on the real p3 / p9 (pymupdf words, trimmed)."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import alko_eti_sheet as eti
import webasto_five_language_list as wf


class DropSpacer(unittest.TestCase):
    hdr = [(41.4, 538.9, 90.0, 552.0), (90.0, 538.9, 319.0, 552.0), None, (319.0, 538.9, 405.7, 552.0)]

    def rows(self, spacer=(90.0, 556.0, 94.0, 570.0)):
        return [eti._Row(self.hdr), eti._Row([(41.4, 556.0, 90.0, 570.0), spacer, (94.0, 556.0, 319.0, 570.0),
                                              (319.0, 556.0, 405.7, 570.0)])]

    def test_spacer_merged_into_description(self):
        out = eti._drop_spacer(self.rows(), [(100.0, 558.0, 150.0, 566.0, "Skt.-Mutter")])
        self.assertEqual([len(r.cells) for r in out], [3, 3])
        self.assertEqual(out[1].cells[1], (90.0, 556.0, 319.0, 570.0))
        self.assertEqual(len(eti._column_groups(self.rows(), [])), 1)

    def test_word_in_spacer_keeps_table_unchanged(self):
        rows = self.rows()
        self.assertIs(eti._drop_spacer(rows, [(90.5, 558.0, 93.5, 566.0, "x")]), rows)

    def test_wide_second_cell_is_not_a_spacer(self):
        rows = self.rows(spacer=(90.0, 556.0, 140.0, 570.0))
        self.assertIs(eti._drop_spacer(rows, []), rows)


def W(x0, y0, text, h=8.0):
    return (x0, y0, x0 + 6.0 * len(text), y0 + h, text)


HEADER = [W(15, 440, "Pos."), W(43, 440, "Stück"), W(131, 440, "Bestell_nr."), W(173, 440, "Benennung"),
          W(276, 440, "Description"), W(375, 440, "Désignation"), W(475, 440, "Bemerkungen"), W(475, 477, "Anmärking"),
          W(15, 69, "Control"), W(60, 69, "Units"), W(90, 69, "/"), W(100, 69, "Elektrische"), W(160, 69, "Bedienteile"),
          W(220, 69, "/"), W(230, 69, "Éléments")]


class FiveLanguage(unittest.TestCase):
    def test_english_stops_at_italian_and_cross_reference_holds(self):
        words = HEADER + [
            W(26, 618, "3"), W(57, 618, "1"), W(136, 618, "24375A"), W(173, 618, "Steuergerät"), W(220, 618, "SG"),
            W(278, 618, "Electronic"), W(310, 618, "control"), W(278, 626, "12V"), W(277, 636, "Centralina"),
            W(26, 650, "3"), W(57, 650, "1"), W(136, 650, "24376E"), W(173, 651, "Steuergerät"),
            W(278, 650, "Electronic"), W(278, 659, "24V"), W(171, 683, "replaced"), W(222, 683, "with"),
            W(247, 683, "24376E")]
        rows, held = wf.read_page(words, 842.0)
        self.assertEqual([(r["number"], r["en"], r["section"]) for r in rows],
                         [("24375A", "Electronic control 12V", "Control Units")])
        self.assertEqual([h["number"] for h in held], ["24376E"])

    def test_remarks_hold_the_row(self):
        words = HEADER + [W(26, 600, "1"), W(136, 600, "483931"), W(173, 600, "Brennstoffschlauch"),
                          W(278, 600, "Fuel"), W(300, 600, "hose"), W(475, 600, "Meterware")]
        rows, held = wf.read_page(words, 842.0)
        self.assertEqual(rows, [])
        self.assertTrue(held[0]["reason"].startswith("remarks printed"))


if __name__ == "__main__":
    unittest.main()
