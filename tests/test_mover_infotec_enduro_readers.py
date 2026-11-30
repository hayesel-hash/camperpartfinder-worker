"""alko_mover_brochure.py, thule_infotec_kits.py and enduro_spare_parts.py on synthetic word boxes shaped like the 30 Nov 2026
uploads (AL-KO 499 796 D p6-7, Thule InfoTec 2020-05 p108 / p112, Enduro 99472 p5); numbers copied from the PDFs."""
import os
import sys
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import alko_mover_brochure as amb  # noqa: E402
import enduro_spare_parts as esp  # noqa: E402
import thule_infotec_kits as tik  # noqa: E402


def w(x, top, text, h=9, width=None):
    return (x, top, x + (width or 6 * len(text)), top + h, text)


class AlkoMoverBrochureTest(unittest.TestCase):
    def test_overview_table_rows(self):
        words = [w(42, 140, "RANGIERSYSTEM", 14), w(160, 140, "RANGER", 14),
                 w(48, 162, "Typ"), w(140, 162, "Achsen"), w(220, 162, "Gewicht"), w(300, 162, "Best.-Nr."), w(220, 172, "kg"),
                 w(48, 195, "S21"), w(70, 195, "(Einachser)"), w(140, 195, "1"), w(220, 195, "37"), w(300, 195, "1731051"),
                 w(48, 215, "TS411"), w(80, 215, "(Tandem)"), w(140, 215, "2"), w(220, 215, "74"), w(300, 215, "1731211")]
        rows, held = amb.read_page(words)
        self.assertEqual(held, [])
        self.assertEqual(rows[0][:2], ("1731051", "RANGIERSYSTEM RANGER S21 (Einachser) - Achsen 1 - Gewicht 37 kg"))
        self.assertEqual(rows[1][0], "1731211")

    def test_mounting_kit_row(self):
        words = [w(42, 140, "OPTIONALES", 14), w(130, 140, "MONTAGEZUBEHÖR", 14),
                 w(45, 162, "Zusatzkit"), w(100, 162, "für"), w(220, 162, "Inhalt"), w(330, 162, "empfohlen"),
                 w(400, 162, "empfohlen"), w(480, 162, "Best.-Nr."), w(330, 171, "MAMMUT"), w(400, 171, "RANGER"),
                 w(45, 190, "Zusatzkit"), w(100, 190, "AL-KO"), w(140, 190, "Vario"), w(175, 190, "II"),
                 w(45, 200, "(Montage"), w(100, 200, "vor"), w(125, 200, "Achse)"),
                 w(220, 192, "2"), w(230, 192, "Adapterbleche"),
                 w(330, 196, "–"), w(400, 196, "X"), w(480, 196, "1731044")]
        rows, held = amb.read_page(words)
        self.assertEqual(held, [])
        self.assertEqual(rows, [("1731044", "Zusatzkit AL-KO Vario II (Montage vor Achse) (Inhalt: 2 Adapterbleche; "
                                            "empfohlen für MAMMUT: –, RANGER: X)", "OPTIONALES MONTAGEZUBEHÖR")])


class ThuleInfotecTest(unittest.TestCase):
    def test_box_line_and_length_colour_matrix(self):
        words = [w(70, 100, "Thule", 20), w(140, 100, "Tent", 20), w(190, 100, "LED", 20),
                 w(90, 300, "307063"), w(180, 300, "Thule"), w(215, 300, "Awning"), w(260, 300, "Kit"),
                 w(70, 400, "LENGTH"), w(330, 400, "WHITE"), w(400, 400, "ANODISED"), w(470, 400, "ANTHRACITE"),
                 w(75, 415, "3.00"), w(100, 415, "m"), w(150, 415, "1.2"), w(165, 415, "kg"),
                 w(330, 415, "301250"), w(400, 415, "301255"), w(470, 415, "301260")]
        rows, held = tik.read_page(words)
        self.assertIn(("307063", "Thule Awning Kit"), rows)
        self.assertIn(("301255", "Thule Tent LED - 3.00 m - ANODISED"), rows)
        self.assertEqual(len(rows), 4)

    def test_label_row_matrix_and_overview_numbers_held(self):
        words = [w(70, 100, "Thule", 20), w(140, 100, "Windslip", 20),
                 w(250, 300, "AWNING"), w(300, 300, "TENT"), w(335, 300, "LENGTH"),
                 w(75, 315, "3.00"), w(100, 315, "m"), w(125, 315, "3.25"), w(150, 315, "m"), w(175, 315, "3.50"), w(200, 315, "m"),
                 w(75, 330, "309613"), w(125, 330, "309614"), w(175, 330, "309615"),
                 w(300, 500, "307205"), w(345, 500, "|"), w(355, 500, "307206")]
        rows, held = tik.read_page(words)
        self.assertEqual(rows, [("309613", "Thule Windslip - awning tent length 3.00 m"),
                                ("309614", "Thule Windslip - awning tent length 3.25 m"),
                                ("309615", "Thule Windslip - awning tent length 3.50 m")])
        self.assertEqual({h[0] for h in held}, {"307205", "307206"})


def ew(x, top, text, size=12, width=None):
    return (x, top, x + (width or 5 * len(text)), top + size, text, size)


class EnduroTest(unittest.TestCase):
    def test_rows_model_block_and_shorthand(self):
        words = [ew(516, 23, "EM303", 18, 46), ew(564, 22, "+", 10.5, 5), ew(516, 42, "Art.-Nr."), ew(553, 42, "11795"),
                 ew(75, 78, "Verkleidungen"), ew(140, 78, "und"), ew(160, 78, "Abdeckungen"),
                 ew(94, 95, "13,"), ew(110, 95, "46"), ew(156, 95, "Abdeckung"), ew(205, 95, "A/B-Motor"),
                 ew(344, 95, "Art.-Nr."), ew(375, 95, "90992/3"),
                 ew(94, 112, "1d"), ew(104, 112, "ab"), ew(117, 112, "2016"), ew(156, 112, "E-Motor"), ew(195, 112, "Kohlen"),
                 ew(344, 112, "Art.-Nr."), ew(375, 112, "90961"),
                 ew(94, 129, "k"), ew(156, 129, "Isolierkappen"), ew(344, 129, "Art.-Nr."), ew(375, 129, "90899")]
        rows, held = esp.read_page(words)
        self.assertIn(("11795", "Enduro EM303+", "Enduro EM303+"), rows)
        self.assertIn(("90961", "E-Motor Kohlen", "Enduro EM303+: Verkleidungen und Abdeckungen"), rows)
        self.assertIn(("90899", "Isolierkappen", "Enduro EM303+: Verkleidungen und Abdeckungen"), rows)
        self.assertEqual([h[0] for h in held], ["90992/3"])


if __name__ == "__main__":
    unittest.main()
