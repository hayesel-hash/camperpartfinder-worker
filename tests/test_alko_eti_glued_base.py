"""ETI 811712 (30 Nov ~03:00 scheduled intake): when a multi-number row prints its variants RIGHT-aligned and the base name only
once, on the first number's line ("BRAKING PLATE LEFT 2051 AAA" over "RIGHT 2051 AAA"), glued_base() splits the first line where
the other lines start.  Centred variants (auto-reverse lever "LEFT" over a "RIGHT" that starts further right and ends further
right) are not right-aligned and stay held.  Word boxes as on the real sheet (pymupdf words)."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import alko_eti_sheet as eti


class GluedBase(unittest.TestCase):
    def test_braking_plate_left_right(self):
        desc = [(72.12, 469.15, 100.57, 476.25, "BRAKING"), (102.34, 469.15, 122.41, 476.25, "PLATE"),
                (127.75, 469.15, 143.15, 476.25, "LEFT"), (145.02, 469.15, 158.99, 476.25, "2051"),
                (160.73, 469.15, 173.36, 476.25, "AAA"),
                (126.12, 478.87, 145.85, 485.97, "RIGHT"), (147.72, 478.87, 161.69, 485.97, "2051"),
                (163.43, 478.87, 176.07, 485.97, "AAA")]
        nums = [(240.29, 469.03, 264.71, 476.13, "1650403"), (240.29, 478.75, 264.71, 485.85, "1650404")]
        rows, held = eti.name_row(desc, nums)
        self.assertEqual(held, [])
        self.assertEqual(sorted(rows), [("1650403", "BRAKING PLATE - LEFT 2051 AAA"), ("1650404", "BRAKING PLATE - RIGHT 2051 AAA")])

    def test_bowden_cable_lengths(self):
        # first, second and sixth line of item 1 (the "1130 / 1326 LONG" line starts furthest left, at x 169.82)
        desc = [(72.12, 371.83, 111.39, 378.93, "MOUNTABLE"), (113.14, 371.83, 141.84, 378.93, "BOWDEN"),
                (143.61, 371.83, 164.28, 378.93, "CABLE"), (173.21, 371.83, 183.7, 378.93, "350"),
                (185.44, 371.83, 187.2, 378.93, "/"), (189.02, 371.83, 199.52, 378.93, "546"),
                (201.25, 371.83, 219.16, 378.93, "LONG"),
                (176.78, 381.55, 187.27, 388.65, "530"), (189.01, 381.55, 190.78, 388.65, "/"),
                (192.6, 381.55, 203.09, 388.65, "726"), (204.83, 381.55, 222.74, 388.65, "LONG"),
                (169.82, 420.43, 183.79, 427.53, "1130"), (185.53, 420.43, 187.3, 427.53, "/"),
                (189.12, 420.43, 203.09, 427.53, "1326"), (204.83, 420.43, 222.74, 427.53, "LONG")]
        nums = [(241.97, 371.83, 262.91, 378.93, "247281"), (241.97, 381.55, 262.91, 388.65, "247282"),
                (241.97, 420.43, 262.91, 427.53, "247286")]
        rows, held = eti.name_row(desc, nums)
        self.assertEqual(held, [])
        self.assertEqual(sorted(rows), [("247281", "MOUNTABLE BOWDEN CABLE - 350 / 546 LONG"),
                                        ("247282", "MOUNTABLE BOWDEN CABLE - 530 / 726 LONG"),
                                        ("247286", "MOUNTABLE BOWDEN CABLE - 1130 / 1326 LONG")])

    def test_centred_variant_held(self):
        desc = [(72.12, 575.98, 122.07, 583.08, "AUTO-REVERSE"), (123.81, 575.98, 144.48, 583.08, "LEVER"),
                (146.24, 575.98, 161.64, 583.08, "LEFT"), (149.52, 585.7, 169.25, 592.8, "RIGHT")]
        nums = [(241.97, 575.98, 262.91, 583.08, "571386"), (241.97, 585.7, 262.91, 592.8, "571387")]
        rows, held = eti.name_row(desc, nums)
        self.assertEqual(rows, [])
        self.assertEqual({h[1] for h in held}, {"variant lines without a separate base line"})

    def test_overlapping_base_held(self):
        # the second line starts under the base's last word: no clean split, so held
        desc = [(72.0, 10.0, 100.0, 17.0, "WHEEL"), (102.0, 10.0, 125.0, 17.0, "BOLT"), (130.0, 10.0, 160.0, 17.0, "M12"),
                (110.0, 20.0, 160.0, 27.0, "CONUS-M12")]
        nums = [(240.0, 10.0, 262.0, 17.0, "1111111"), (240.0, 20.0, 262.0, 27.0, "2222222")]
        rows, held = eti.name_row(desc, nums)
        self.assertEqual(rows, [])
        self.assertEqual(len(held), 2)


class FullLinesAndDuplicates(unittest.TestCase):
    def test_full_name_on_every_line(self):
        # ETI 811213 item 9 (word boxes as on the sheet): each line repeats the item name -> each line is the full name
        desc = [(160.0, 808.0, 248.0, 818.0, "Übersetzungshebel"), (251.0, 808.0, 270.0, 818.0, "links"),
                (160.0, 823.0, 248.0, 833.0, "Übersetzungshebel"), (251.0, 823.0, 276.0, 833.0, "rechts")]
        nums = [(346.0, 808.0, 380.0, 818.0, "384308"), (346.0, 823.0, 380.0, 833.0, "384309")]
        rows, held = eti.name_row(desc, nums)
        self.assertEqual(held, [])
        self.assertEqual(sorted(rows), [("384308", "Übersetzungshebel links"), ("384309", "Übersetzungshebel rechts")])

    def test_same_number_on_two_lines_held(self):
        # ETI 811231 item 4: "TENSION SPRING LEFT 2187370003" / "TENSION SPRING RIGHT 2187370003" -> neither name is given
        desc = [(80.0, 500.0, 120.0, 508.0, "TENSION"), (122.0, 500.0, 150.0, 508.0, "SPRING"), (152.0, 500.0, 170.0, 508.0, "LEFT"),
                (80.0, 510.0, 120.0, 518.0, "TENSION"), (122.0, 510.0, 150.0, 518.0, "SPRING"), (152.0, 510.0, 175.0, 518.0, "RIGHT")]
        nums = [(240.0, 500.0, 275.0, 508.0, "2187370003"), (240.0, 510.0, 275.0, 518.0, "2187370003")]
        rows, held = eti.name_row(desc, nums)
        self.assertEqual(rows, [])
        self.assertEqual([(h[0], h[1]) for h in held], [("2187370003", "same number printed on two lines of the row")])

    def test_duplicate_does_not_hide_the_other_numbers(self):
        # ETI 811237 item 30: base line "Achsstummel für" + variants; 581043 printed under two variants -> only 581043 held
        desc = [(337.0, 556.0, 375.0, 564.0, "Achsstummel"), (378.0, 556.0, 388.0, 564.0, "für"),
                (337.0, 567.0, 383.0, 575.0, "Stabilformhebel"), (385.0, 567.0, 420.0, 575.0, "bis900"),
                (337.0, 577.0, 383.0, 585.0, "Stabilformhebel"), (385.0, 577.0, 440.0, 585.0, "900-1300LL"),
                (337.0, 587.0, 383.0, 595.0, "Stabilformhebel"), (385.0, 587.0, 440.0, 595.0, "900-1500SL"),
                (337.0, 598.0, 383.0, 606.0, "Schmiedehebel"), (385.0, 598.0, 440.0, 606.0, "900-1500SL")]
        nums = [(505.0, 567.0, 530.0, 575.0, "583563"), (505.0, 577.0, 530.0, 585.0, "581043"),
                (505.0, 587.0, 530.0, 595.0, "581043"), (505.0, 598.0, 530.0, 606.0, "583664")]
        rows, held = eti.name_row(desc, nums)
        self.assertEqual(sorted(r[0] for r in rows), ["583563", "583664"])
        self.assertEqual([h[0] for h in held], ["581043"])


if __name__ == "__main__":
    unittest.main()
