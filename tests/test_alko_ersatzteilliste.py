"""alko_ersatzteilliste.py on synthetic word boxes shaped like the old German AL-KO "Ersatzteilliste" ETI sheets uploaded
30 Nov 2026 (ETI 811035 left table, ETI 811061 Bowdenzug / Bremstrommel rows, ETI 811066 blank line before Pos 26);
coordinates and numbers copied from the PDFs."""
import os
import sys
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import alko_ersatzteilliste as ael  # noqa: E402


def w(x, top, text, h=11, width=None):
    return (x, top, x + (width or 4.4 * len(text)), top + h, text)


def header(top=175, num="Ersatzteil-", pos_x=75, num_x=247):
    return [w(pos_x, top, "Pos.", width=17), w(143, top, "Benennung", width=47), w(num_x, top - 4, num, width=38),
            w(num_x + 3, top + 8, "Nummer", width=34)]


class ParseNumberTest(unittest.TestCase):
    def test_spaced_groups_and_labels(self):
        self.assertEqual(ael.parse_number([w(265, 0, "357"), w(281, 0, "419")]), ("", "357419"))
        self.assertEqual(ael.parse_number([w(243, 0, "217"), w(259, 0, "171"), w(274, 0, "00"), w(285, 0, "01")]),
                         ("", "2171710001"))
        self.assertEqual(ael.parse_number([w(238, 0, "NATO"), w(265, 0, "357"), w(281, 0, "420")]), ("NATO", "357420"))
        self.assertEqual(ael.parse_number([w(255, 0, "1213889")]), ("", "1213889"))

    def test_rejects_odd_shapes(self):
        self.assertIsNone(ael.parse_number([w(265, 0, "35"), w(281, 0, "419")]))
        self.assertIsNone(ael.parse_number([w(265, 0, "Bestellung")]))
        self.assertIsNone(ael.parse_number([w(265, 0, "123456")]))


class RowAssemblyTest(unittest.TestCase):
    def test_single_number_rows_and_labelled_variants(self):
        words = header() + [
            w(82, 199, "1"), w(100, 199, "Zugöse", width=28), w(130, 199, "(ohne", width=24),
            w(156, 199, "Befestigungsmaterial)", width=74),
            w(238, 199, "DIN", width=16), w(265, 199, "357", width=13), w(281, 199, "419", width=13),
            w(238, 208, "NATO", width=22), w(265, 208, "357", width=13), w(281, 208, "420", width=13),
            w(82, 231, "2"), w(100, 231, "Stoßdämpfer", width=49), w(265, 231, "370", width=13), w(281, 231, "558", width=13),
            # drawing label far below the table is not part of the last row
            w(105, 655, "Typ", width=14), w(121, 655, "eingeprägt", width=40)]
        rows, held = ael.read_words(words)
        self.assertEqual(held, [])
        self.assertEqual([r[:2] for r in rows], [
            ("357419", "Zugöse (ohne Befestigungsmaterial) - DIN"),
            ("357420", "Zugöse (ohne Befestigungsmaterial) - NATO"),
            ("370558", "Stoßdämpfer")])

    def test_variant_part_after_gap(self):
        words = header(167, "Zeichnungs-", pos_x=67, num_x=230) + [
            w(73, 392, "9"), w(91, 392, "Bremstrommel", width=55), w(155, 392, "98x4", width=19),
            w(190, 392, "M12x1,5", width=33), w(257, 392, "589", width=13), w(273, 392, "732", width=13),
            w(155, 403, "100x4", width=23), w(190, 403, "M12x1,5", width=33), w(257, 403, "589", width=13),
            w(273, 403, "725", width=13)]
        rows, held = ael.read_words(words)
        self.assertEqual(held, [])
        self.assertEqual([r[:2] for r in rows], [("589732", "Bremstrommel - 98x4 M12x1,5"),
                                                 ("589725", "Bremstrommel - 100x4 M12x1,5")])

    def test_blank_line_before_next_pos_keeps_the_table_going(self):
        words = header() + [
            w(82, 199, "25"), w(100, 199, "Federring", width=36), w(265, 199, "702", width=13), w(281, 199, "000", width=13),
            w(82, 230, "26"), w(100, 230, "Anbaufall", width=36),
            w(80, 242, "26.1"), w(100, 242, "Klemmteil", width=36), w(250, 242, "205", width=13), w(266, 242, "318", width=13),
            w(282, 242, "02", width=9)]
        rows, held = ael.read_words(words)
        self.assertIn(("20531802", "Klemmteil"), [r[:2] for r in rows])

    def test_unclear_multi_number_row_is_held(self):
        words = header() + [
            w(82, 199, "6"), w(100, 199, "Skt.-Schraube", width=55), w(265, 199, "700", width=13), w(281, 199, "281", width=13),
            w(100, 209, "(für", width=16), w(118, 209, "DIN)", width=20),
            w(100, 219, "Skt.-Schraube", width=55), w(265, 219, "701", width=13), w(281, 219, "959", width=13),
            w(100, 229, "(für", width=16), w(118, 229, "Ring)", width=20)]
        rows, held = ael.read_words(words)
        self.assertEqual(rows, [])
        self.assertEqual(held[0][2], "description line without a number below the first number")


if __name__ == "__main__":
    unittest.main()
