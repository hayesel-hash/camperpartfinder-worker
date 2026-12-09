"""Synthetic-layout tests for wap_spare_parts.py (WAP spare parts catalogue 03/2015) and dexter_v124_genuine_tables.py
(Dexter V1-24 GENUINE DEXTER tables incl. LEFT-HAND / RIGHT-HAND), 9 Dec 2026 :49 intake run. Coordinates follow the real
pages (WAP p39, Dexter pp 194-258 p6 and pp 259-322 p47)."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import wap_spare_parts as wap
import dexter_v124_genuine_tables as dex


def c(x0, y0, x1, text, k, y1=None):
    return (x0, y0, x1, y1 if y1 is not None else y0 + 8.5, text, k)


WAP_HEADER = [
    c(199, 73, 234, "W 184 RS", "bc"), c(365, 73, 415, "4x100 - ET 35", "bc"), c(447, 73, 497, "5x112 - ET 35", "bc"),
    c(90, 103, 108, "Pos.", "b"), c(117, 95, 231, "Bezeichnung / Bemerkung", "b"),
    c(368, 94, 414, "Artikel-Nr.", "b"), c(450, 94, 497, "Artikel-Nr.", "b"),
    c(371, 111, 408, "Article-No.", "o"), c(454, 111, 491, "Article-No.", "o"),
]


class WapReader(unittest.TestCase):
    def test_merge_touching_upright_letter(self):
        cells = [c(243.5, 558.8, 246.3, "L", "r"), c(246.3, 558.8, 337.7, "inkage for tandem axle M8", "o")]
        self.assertEqual([x[4] for x in wap.merge_touching(cells)], ["Linkage for tandem axle M8"])
        self.assertEqual(wap.merge_touching(cells)[0][5], "o")

    def test_rows_centred_and_split_numbers(self):
        cells = WAP_HEADER + [
            c(92, 137, 106, "B1L", "b"), c(117, 126, 213, "Schwingarm, kpl., links", "b"),
            c(117, 133, 201, "Complete swing arm, left", "o"), c(117, 141, 205, "Bras oscillant, cpl., gauche", "o"),
            c(117, 148, 160, "Pos. (1-21)", "b"), c(369, 137, 410, "8301360L-6", "r"), c(452, 137, 493, "3301359L-6", "r"),
            c(94, 307, 104, "B4", "b"), c(117, 296, 215, "Teilekit Kegelrollenlager", "b"),
            c(117, 304, 175, "Kit roller bearing", "o"), c(415, 307, 447, "8302831", "r"),
        ]
        rows, held, variant = wap.rows_from(cells, 39)
        self.assertEqual(variant, "W 184 RS | 4x100 - ET 35 | 5x112 - ET 35")
        self.assertEqual(held, [])
        self.assertIn((39, "8301360L-6", "Schwingarm, kpl., links / Complete swing arm, left"), rows)
        self.assertIn((39, "3301359L-6", "Schwingarm, kpl., links / Complete swing arm, left"), rows)
        self.assertIn((39, "8302831", "Teilekit Kegelrollenlager / Kit roller bearing"), rows)

    def test_missing_symbol_held(self):
        cells = WAP_HEADER + [
            c(94, 341, 104, "5", "b"), c(117, 334, 270, f"Klemmbock mit Bügel, {wap.GAP} 64", "b"),
            c(117, 341, 276, "Clamping frame with bracket,", "o"), c(415, 341, 450, "8501770-2", "r"),
        ]
        rows, held, _ = wap.rows_from(cells, 67)
        self.assertEqual(rows, [])
        self.assertEqual(held[0]["reason"], "symbol missing from the text layer in the name")


def s(x0, y0, x1, text, font, size=8.0):
    return (x0, y0, x1, y0 + size, text, font, size)


B, BL, L = "InterstateCondensed-Bold", "InterstateCondensed-Blac", "InterstateCondensed-Ligh"


class DexterGenuineTables(unittest.TestCase):
    def lhrh_table(self, heading, top=124):
        h = top + 28
        return [
            s(50, top, 252, heading, B, 14.0),
            s(52, h, 75, "PART #", B), s(118, h, 137, "REF #", B), s(287, h, 329, "DESCRIPTION", B),
            s(460, h, 483, "PART #", B), s(526, h, 545, "REF #", B),
            s(52, h + 10, 91, "K23-312-00", BL), s(118, h + 10, 137, "174626", L),
            s(240, h + 10, 377, "COMPLETE BRAKE ASSEMBLY, UNI-SERVO BOXED", L),
            s(460, h + 10, 500, "K23-313-00", BL), s(526, h + 10, 545, "174651", L),
            s(52, h + 22, 74, "23-312", BL), s(118, h + 22, 137, "174625", L),
            s(250, h + 22, 366, "COMPLETE BRAKE ASSEMBLY, UNI-SERVO", L),
            s(460, h + 22, 483, "23-313", BL), s(526, h + 22, 546, "174650", L),
        ]

    def test_genuine_lh_rh_and_short_forms(self):
        rows, held = dex.rows_from(self.lhrh_table("GENUINE DEXTER BRAKE ASSEMBLIES"), 6)
        self.assertEqual(rows, [
            (6, "K23-312-00", "COMPLETE BRAKE ASSEMBLY, UNI-SERVO BOXED - LH [GENUINE DEXTER BRAKE ASSEMBLIES]"),
            (6, "K23-313-00", "COMPLETE BRAKE ASSEMBLY, UNI-SERVO BOXED - RH [GENUINE DEXTER BRAKE ASSEMBLIES]")])
        self.assertEqual(sorted(h["number"] for h in held), ["23-312", "23-313"])

    def test_other_maker_and_mixed_headings_ignored(self):
        for head in ("TRAILER PARTS PRO BRAKE ASSEMBLIES", "REPLACEMENT COMPONENTS, KODIAK AND DEXTER",
                     "SERVICE PARTS - FITS DEXTER 12,000-16,000 LB AXLES"):
            self.assertEqual(dex.rows_from(self.lhrh_table(head), 6), ([], []), head)

    def test_attribute_only_table(self):
        spans = [
            s(27, 148, 135, "DEXTER ACTUATORS", B, 14.0),
            s(29, 182, 52, "PART #", B), s(101, 182, 120, "REF #", B), s(161, 182, 182, "MODEL", B),
            s(210, 182, 241, "CAPACITY", B), s(427, 182, 448, "BRAKE", B),
            s(29, 241, 75, "D099-384-00", BL), s(101, 241, 120, "302140", L), s(160, 241, 183, "DX8.5L", L),
            s(219, 241, 231, "8.5K", L), s(430, 241, 446, "DRUM", L),
        ]
        rows, held = dex.rows_from(spans, 48)
        self.assertEqual(rows, [(48, "D099-384-00", "MODEL: DX8.5L; CAPACITY: 8.5K; BRAKE: DRUM [DEXTER ACTUATORS]")])


if __name__ == "__main__":
    unittest.main()
