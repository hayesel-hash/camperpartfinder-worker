"""Readers added by the 30 Nov 2026 03:19 intake run: truma_pos_art_sheet.py (Truma German parts-viewer print
"Pos. | Art.-Nr. | Benennung | Information") and the frankana_hersteller_tables.py edition-2026 maker map. Synthetic words with
positions copied from the Ultraheat S 3002 / S 5002 sheet (22-6-2012)."""
import os, sys, unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import truma_pos_art_sheet as t
import frankana_hersteller_tables as f


def W(x0, top, text, h=9):
    return (x0, top, x0 + 6 * len(text), top + h, text)


HEADER = [W(75, 680, "Pos."), W(108, 680, "Art.-Nr."), W(185, 680, "Benennung"), W(330, 680, "Information")]


class TrumaPosArtSheetTest(unittest.TestCase):
    def test_rows_continuation_and_placeholder(self):
        p1 = HEADER + [
            W(75, 715, "01"), W(108, 715, "30030-98600"), W(185, 715, "Bedienteil"), W(232, 715, "Ultraheat"),
            W(330, 715, "ohne"), W(355, 715, "Kabel"), W(385, 715, "-"), W(392, 715, "bis"), W(410, 715, "04/02"),
            W(185, 726, "(Kontinent)"),
            W(75, 742, "04"), W(108, 742, "00000-00100"), W(185, 742, "je"), W(330, 742, "nur"), W(350, 742, "über"),
            W(75, 760, "10"), W(108, 760, "34000-09400"), W(185, 760, "Kabel"), W(215, 760, "5"), W(222, 760, "m"),
            W(75, 1010, "Page"), W(100, 1010, "1"), W(108, 1010, "of"), W(120, 1010, "2"),
        ]
        p2 = [W(75, 60, "30"), W(108, 60, "34201-01"), W(185, 60, "Raumtemperaturfühler"), W(300, 60, "FFC"), W(318, 60, "2")]
        rows, skipped = t.read_pages([p1, p2])
        self.assertEqual([r[2] for r in rows], ["30030-98600", "34000-09400", "34201-01"])
        self.assertEqual(rows[0][3], "Bedienteil Ultraheat (Kontinent) (ohne Kabel - bis 04/02)")
        self.assertEqual(rows[2][0], 2)  # page 2 reuses the page-1 header columns
        self.assertEqual([s["number"] for s in skipped], ["00000-00100"])

    def test_two_numbers_in_art_cell_skipped(self):
        p = HEADER + [W(75, 715, "05"), W(108, 715, "30030-1"), W(150, 715, "30030-2"), W(185, 715, "Teil")]
        rows, skipped = t.read_pages([p])
        self.assertEqual(rows, [])
        self.assertEqual(skipped[0]["reason"], "Art.-Nr. cell not one Truma number")


class FrankanaEdition2026Test(unittest.TestCase):
    def test_maker_map_2026(self):
        f.MAKER_PAGES = f.MAKER_PAGES_2026
        try:
            self.assertEqual(f.maker_of(118), "AL-KO")
            self.assertEqual(f.maker_of(116), "Reich")
            self.assertEqual(f.maker_of(201), "Truma")
            self.assertEqual(f.maker_of(158), "Thetford")
            self.assertIsNone(f.maker_of(63))   # listed under EuroCarry 60-63 and Fiamma 63-67
            self.assertIsNone(f.maker_of(69))   # "Remis, PREMtec" - two makers in one entry
            self.assertIsNone(f.maker_of(119))  # "AL-KO, Winterhoff"
            self.assertIsNone(f.maker_of(280))  # Trittstufen entry does not say which pages are Thule's
        finally:
            f.MAKER_PAGES = f.MAKER_PAGES_2023


import alko_damper_table as dt


class _Page:
    def __init__(self, words):
        self.words = words

    def get_text(self, kind):
        return self.words


def WW(x0, top, text):
    return (x0, top, x0 + 5 * len(text), top + 9, text, 0, 0, 0)


class AlkoDamperTableTest(unittest.TestCase):
    def test_pass_a_columns_page_2_layout(self):
        # header x positions as printed on page 2 (Art.-Nr. 63.5, Auflaufeinrichtung 124.8, Bemerkung 288, Typ 451.2,
        # Ersatz 472.7); the page title also contains "Auflaufeinrichtung" and must not be taken as the header
        words = [WW(202.7, 36.6, "Auflaufeinrichtung"),
                 WW(63.5, 258.9, "Art.-Nr."), WW(124.8, 258.9, "Auflaufeinrichtung"), WW(288, 258.9, "Bemerkung"),
                 WW(451.2, 258.9, "Typ"), WW(472.7, 258.9, "Ersatz"), WW(501, 258.9, "ist"),
                 WW(63.5, 371, "20774504"), WW(124.8, 371, "90S"), WW(288, 371, "bei"), WW(302, 371, "Ersatzstoßdämpfer"),
                 WW(390, 371, "entfällt"), WW(420, 371, "der"), WW(436, 371, "Bolzen"), WW(452, 371, "B"),
                 WW(474, 371, "359987"),
                 WW(63.5, 383, "1206033"), WW(124.8, 383, "130V"), WW(288, 383, "Euro-Bremse"), WW(452, 383, "A")]
        rows = dt.pass_a([_Page(words)])
        self.assertEqual(rows[0], (1, "20774504", "90S", "bei Ersatzstoßdämpfer entfällt der Bolzen", "B", "359987"))
        self.assertEqual(rows[1], (1, "1206033", "130V", "Euro-Bremse", "A", ""))


if __name__ == "__main__":
    unittest.main()
