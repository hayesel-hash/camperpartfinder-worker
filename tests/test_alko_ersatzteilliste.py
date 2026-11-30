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


def header(top=175, num="Ersatzteil-", pos_x=75, num_x=247, ben_x=143):
    return [w(pos_x, top, "Pos.", width=17), w(ben_x, top, "Benennung", width=47), w(num_x, top - 4, num, width=38),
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

    def test_third_table_lower_down_does_not_cut_the_top_left_half(self):
        # ETI 811299 (30 Nov 02:19 upload): two tables side by side at the top and a "Sonderausführung" table under the
        # left one whose "Pos." header stands further right than the top-left "Pos."; before the fix the top-left half
        # ended just left of that lower "Pos." and lost every number cell (18 rows)
        words = (header(175, "Zeichnungs-", pos_x=65, num_x=232) + header(175, "Zeichnungs-", pos_x=310, num_x=475, ben_x=380)
                 + header(665, "Zeichnungs-", pos_x=90, num_x=232, ben_x=150) + [
                     w(66, 214, "2"), w(92, 214, "Skt.-Schraube", width=55), w(256, 214, "701", width=13),
                     w(272, 214, "959", width=13),
                     w(311, 214, "21"), w(333, 214, "Stoßdämpfer", width=49), w(497, 214, "690", width=13),
                     w(513, 214, "388", width=13),
                     w(92, 690, "28"), w(118, 690, "Steckerhalter", width=50), w(160, 690, "7-polig", width=26),
                     w(256, 690, "643", width=13), w(272, 690, "103", width=13)])
        rows, held = ael.read_words(words)
        self.assertEqual(sorted(r[:2] for r in rows), [("643103", "Steckerhalter 7-polig"),
                                                       ("690388", "Stoßdämpfer"), ("701959", "Skt.-Schraube")])

    def test_description_starting_left_of_the_usual_column(self):
        # ETI 811335 right table (30 Nov 14:17 upload): rows 28-47 start their description at x 332.6, rows 48-52 at
        # x 328.3; before the fix "Skt.-Mutter" fell outside the description zone and both passes read "M10 DIN 934-8 A3C"
        words = [w(307.7, 180.9, "Pos.", width=17), w(375.7, 180.9, "Benennung", width=44.2),
                 w(476.3, 180.9, "Zeichnungs-", width=47.8), w(491.4, 192.9, "Nummer", width=32.6),
                 w(307.1, 207.0, "28", width=8.9), w(332.6, 207.0, "Scheibe", width=29.1), w(364.0, 207.0, "10", width=8.9),
                 w(375.1, 207.0, "DIN", width=13.9), w(391.2, 207.0, "1440", width=17.8), w(411.2, 207.0, "A3C", width=15.7),
                 w(495.1, 207.0, "702", width=13.4), w(510.7, 207.0, "796", width=13.4),
                 w(307.1, 220.3, "49", width=8.9), w(328.3, 220.3, "Skt.-Mutter", width=39.4), w(370.0, 220.3, "M10", width=15.5),
                 w(387.7, 220.3, "DIN", width=13.9), w(403.8, 220.3, "934-8", width=20.4), w(426.5, 220.3, "A3C", width=15.6),
                 w(495.1, 220.3, "700", width=13.4), w(510.7, 220.3, "109", width=13.4)]
        rows, held = ael.read_words(words)
        self.assertEqual(held, [])
        self.assertEqual([r[:2] for r in rows], [("702796", "Scheibe 10 DIN 1440 A3C"),
                                                 ("700109", "Skt.-Mutter M10 DIN 934-8 A3C")])

    def test_sheet_notes_end_the_table(self):
        # ETI 811037 (30 Nov 14:18 upload): the bold notes follow Pos 24 with no 15 pt gap; before the fix the row was
        # "Scheibe Bestellung die ETI-Nr. angeben" ("Bitte bei" sits left of the description zone)
        words = header(176, pos_x=318, num_x=470, ben_x=380) + [
            w(320, 365, "24", width=9), w(342, 365, "Scheibe", width=30), w(497, 365, "700", width=13),
            w(513, 365, "140", width=13),
            w(322, 380, "AE", width=11), w(335, 380, "=", width=5), w(343, 380, "Auflaufeinrichtung", width=75),
            w(322, 393, "Bitte", width=20), w(344, 393, "bei", width=13), w(359, 393, "Bestellung", width=45),
            w(406, 393, "die", width=13), w(421, 393, "ETI-Nr.", width=30), w(453, 393, "angeben", width=35)]
        rows, held = ael.read_words(words)
        self.assertEqual(held, [])
        self.assertEqual([r[:2] for r in rows], [("700140", "Scheibe")])


if __name__ == "__main__":
    unittest.main()
