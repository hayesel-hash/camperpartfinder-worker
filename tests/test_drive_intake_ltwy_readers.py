"""Readers added by the 29 Nov ~14:49 scheduled intake (:49 run): dometic_ac_sheet_rows.py (rows of Dometic roof A/C parts
lists the first two readers left unread) and atwood_service_tank_kits.py (Atwood service-tank-kit dot matrix). Word
positions follow the real sheets (Dometic 620315.421 form 3106797.024 pp 5 / 8; Atwood 2007 manual printed p40)."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import dometic_ac_sheet_rows as dac
import atwood_service_tank_kits as tank
import thetford_repair_instruction_parts as tri


def w(x0, y, text, width=None):
    width = width if width is not None else 5.5 * len(text)
    return (x0, y - 8, x0 + width, y, text)


class DometicSheetRows(unittest.TestCase):
    HDR = [w(78, 60, "Index"), w(121, 60, "Description"), w(318, 60, "Part"), w(337, 60, "No.")]

    def test_see_note_rows_take_the_note_text(self):
        words = self.HDR + [
            w(85, 740, "70"), w(121, 740, "Insulation,"), w(166, 740, "left"), w(184, 740, "scroll"),
            w(315, 740, "3107856.001", 47), w(365, 740, "-", 3), w(371, 740, "See"), w(390, 740, "Note"), w(412, 740, "2", 4),
            w(393, 479, "NOTE", 31), w(426, 479, "2:", 10),
            w(85, 480.7, "42"), w(121, 480.7, "Panel,"), w(315, 480.7, "3104412.006", 47),
            w(407, 491.8, "Used", 24), w(434, 491.8, "on", 11), w(448, 491.8, "620315.421C", 60), w(511, 491.8, "Only", 20)]
        rows = dac.page_rows(words)
        self.assertIn(("70", "3107856.001", "Insulation, left scroll (NOTE 2: Used on 620315.421C Only)"), rows)
        self.assertIn(("42", "3104412.006", "Panel,"), rows)

    def test_option_box_number_on_the_same_baseline_is_not_the_rows(self):
        # a Customer Option box printed right of the table shares the table's baselines
        words = self.HDR + [w(85, 270, "23"), w(121, 270, "Plate,"), w(150, 270, "evap."), w(178, 270, "close-off"),
                            w(388, 270, "3105935.005", 47), w(440, 270, "Cover"),
                            w(121, 280, "[Split"), w(150, 280, "and"), w(170, 280, "use"), w(190, 280, "(1)"),
                            w(205, 280, "each"), w(230, 280, "side]"), w(315, 280, "3102512.021", 47),
                            w(388, 280, "3105935.013", 47)]
        rows = dac.page_rows(words)
        self.assertEqual(rows, [("23", "3102512.021", "Plate, evap. close-off [Split and use (1) each side]")])

    def test_kit_columns_labelled_unless_the_number_is_in_every_column(self):
        words = [w(369, 124, "3106486.008", 47), w(459, 124, "3106486.016", 47),
                 w(171, 133, "Index"), w(194, 133, "#"), w(227, 133, "Description"), w(375, 133, "Part"),
                 w(395, 133, "No."), w(467, 133, "Part"), w(485, 133, "No."),
                 w(171, 155, "G1"), w(207, 155, "Cap,"), w(231, 155, "sensor"), w(366, 155, "3106488.012", 47),
                 w(459, 155, "3106488.012", 47),
                 w(171, 167, "G2"), w(207, 167, "Sensor"), w(365, 167, "3106484.004", 47), w(459, 167, "3106484.011", 47)]
        rows = dac.page_rows(words)
        self.assertIn(("G1", "3106488.012", "Cap, sensor"), rows)
        self.assertIn(("G2", "3106484.004", "Sensor [column 3106486.008]"), rows)
        self.assertIn(("G2", "3106484.011", "Sensor [column 3106486.016]"), rows)
        self.assertEqual(len(rows), 3)

    def test_note1_use_lines(self):
        words = [w(393, 417.9, "Models", 34), w(430, 417.9, "ending", 33), w(466, 417.9, "in", 9),
                 w(477, 417.9, ".421C:", 30), w(85, 416.5, "40"), w(121, 416.5, "AC"),
                 w(407, 429.8, "Use", 18), w(428, 429.8, "3107746.012", 59), w(490, 429.8, "Polar", 23),
                 w(516, 429.8, "White", 25), w(544, 429.8, "Shroud", 33)]
        self.assertEqual(dac.page_rows(words),
                         [("NOTE 1", "3107746.012", "Polar White Shroud (NOTE 1: Models ending in .421C)")])


class AtwoodTankKits(unittest.TestCase):
    def test_dots_to_kits_with_headings(self):
        headers = [(250.0, "91411"), (269.0, "91412"), (288.0, "91591")]
        words = [(80.9, 155.0, "GAS"), (88.1, 166.4, "G6A-2,"), (116.8, 166.4, "G6A-3"),
                 (80.9, 193.5, "GAS"), (99.9, 193.5, "PILOT-RELIGHT"), (88.1, 206.0, "G6A-6P,"), (120.9, 206.0, "G6A-7P"),
                 (80.9, 640.0, "HEAT"), (110.0, 640.0, "EXCHANGE"), (88.1, 652.0, "GH6-3")]
        dots = [(269.9, 166.1), (269.9, 205.7), (249.6, 651.7), (90.1, 700.0)]  # last one: a note bullet
        kits, problems = tank.build(headers, dots, words)
        self.assertEqual(problems, [])
        self.assertEqual(kits, [("91411", "Service tank kit [HEAT EXCHANGE: GH6-3]"),
                                ("91412", "Service tank kit [GAS: G6A-2, G6A-3; GAS PILOT-RELIGHT: G6A-6P, G6A-7P]"),
                                ("91591", "Service tank kit")])

    def test_dot_between_columns_is_reported(self):
        kits, problems = tank.build([(250.0, "91411"), (269.0, "91412")], [(259.5, 166.1)],
                                    [(80.9, 155.0, "GAS"), (88.1, 166.4, "G6A-2")])
        self.assertEqual(len(problems), 1)


class ThetfordRepairInstructions(unittest.TestCase):
    TEXT = """Repair instruction
A
Description: Fin clip
Part Number: 623059
Look for Service Centres, Point of Sale addresses and other
11/10
634522
"""

    def test_pair_read_and_footer_number_ignored(self):
        self.assertEqual(tri.page_rows(self.TEXT), [("Fin clip", "623059")])
        kept, held = tri.classify([(1, "Fin clip", "623059")])
        self.assertEqual(kept, {"623059": (1, "Fin clip")})

    def test_holds(self):
        rows = [(3, "Flip top cover", "623615/623616"), (14, "Bottle retainer", "62304212"),
                (13, "C2 C3 C4 C200 Automatic vent", "23722-74"),
                (15, "SR HEATER AC 190W", "631752 SR HEATER 12V 190W"), (16, "Heater N145", "631752 SR HEATER 12V 190W"),
                (20, "SC200CW Pump retainer", "23845")]
        kept, held = tri.classify(rows)
        self.assertEqual(kept, {"23845": (20, "SC200CW Pump retainer")})
        self.assertEqual(len(held), 5)  # the two 631752 cells carry other numbers ("12V 190W")
        kept, held = tri.classify([(1, "C2 C3 C4 Float vent (produced before June", "21510"),
                                   (2, "C250 CWE Additional Drain Tube", "93073 & 24073")])
        self.assertEqual(kept, {})
        self.assertEqual(len(held), 2)


if __name__ == "__main__":
    unittest.main()
