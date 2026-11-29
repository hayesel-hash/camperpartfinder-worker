"""Baldinger Ersatzteilkatalog (gültig ab 1.4.2026): row logic on synthetic table rows shaped like pages 3, 5, 11 and 18
(cell text copied from the PDF, 29 Nov 2026)."""
import os, re, sys, unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import baldinger_spare_parts as b


class BaldingerRowsTest(unittest.TestCase):
    def test_header_and_empty_number_rows_are_dropped(self):
        rows = b.norm_rows([["Pos", "Bezeichnung", "", "", "Trucknr"],
                            ["1", "Achskörper UL Achse", "", "", "7852"],
                            ["12-15", "Siehe nächstes Kapitel ABS-Sensoren", "", "", ""],
                            ["7.1", "M6 Gelenk", None, None, "7937"]])
        self.assertEqual(rows, [("1", "7852", "Achskörper UL Achse"), ("7.1", "7937", "M6 Gelenk")])

    def test_multi_line_description_is_joined_and_notes_kept(self):
        rows = b.norm_rows([["", "UL Bremsschlauch mit Mutter M16 Stahlflex Bei Wechsel\nAchsweise ersetzen", "8104"]])
        self.assertEqual(rows, [("", "8104", "UL Bremsschlauch mit Mutter M16 Stahlflex Bei Wechsel Achsweise ersetzen")])

    def test_several_numbers_stay_in_one_cell(self):
        # p11: the hose and its nut share one number cell -> the reader holds it (two numbers)
        rows = b.norm_rows([["", "10’’ Bremsschlauch mit Mutter M16 / 458 mm\nWird ersetzt durch 8104", "", "2672\n5181"]])
        self.assertEqual(len([x for x in re.split(r"[\s/]+", rows[0][1]) if x]), 2)

    def test_other_maker_rows_are_recognised(self):
        self.assertIsNotNone(b.OTHER_MAKER.search('ALKO 10" Achse starr, 1400Kg inkl.:'))
        self.assertIsNotNone(b.OTHER_MAKER.search("13'' Reifen Trailermaxx CR966 M+S (Sommer)"))
        self.assertIsNotNone(b.OTHER_MAKER.search("Bowdenzug vorne Glocke AL-KO (HL 770mm)"))
        self.assertIsNone(b.OTHER_MAKER.search("Zylinderkopfschraube M10X1X40 12.9 mit Loctite 278"))
        self.assertIsNone(b.OTHER_MAKER.search("Puffer zu Baldinger 1.13a"))

    def test_footnote_marks_are_stripped_only_after_their_word(self):
        marks = {("Bremssattel", "9"), ("Bremsbelagset", "7")}
        self.assertEqual(b.strip_marks("Führungsbolzen Bremssattel9 / 2 Stk pro Sattel", marks),
                         "Führungsbolzen Bremssattel / 2 Stk pro Sattel")
        self.assertEqual(b.strip_marks("13» Bremsbelagset7", marks), "13» Bremsbelagset")
        self.assertEqual(b.strip_marks("U-Scheibe 13.5X24X2.5 HV20076", marks), "U-Scheibe 13.5X24X2.5 HV20076")

    def test_toc_sections(self):
        toc = [(2, "Baldinger Ultra Light Achse"), (6, "Verschiebemechanismus zu Baldinger UL 1.13"), (35, "Elektromaterial")]
        self.assertEqual(b.section_of(toc, 5), "Baldinger Ultra Light Achse")
        self.assertEqual(b.section_of(toc, 6), "Verschiebemechanismus zu Baldinger UL 1.13")
        self.assertTrue(b.TOC.match("Elektromaterial .............................. 35"))


if __name__ == "__main__":
    unittest.main()
