"""ETI 811642 (30 Nov ~06:40 scheduled intake): Pos. 11 prints "UMLENKHEBEL KOMPLETT", then the sub-heading "DEICHSELPROFIL
GEKRÖPFT" over three numbers and "DEICHSELPROFIL GERADE" over three more.  Joining every non-number line into one base name
gave 694106 and 695298 the same name, so a row with a base line between two number lines is held.  Word boxes from the real
sheet (pymupdf words, lines shortened to the words that matter)."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import alko_eti_sheet as eti


class SubHeading(unittest.TestCase):
    def test_interleaved_sub_heading_is_held(self):
        desc = [(66.96, 455.98, 116.33, 462.4, "UMLENKHEBEL"), (117.93, 455.98, 152.0, 462.4, "KOMPLETT"),
                (66.96, 464.54, 116.33, 470.96, "DEICHSELPROFIL"), (117.93, 464.54, 150.0, 470.96, "GEKRÖPFT"),
                (146.9, 473.06, 183.37, 479.48, "RADBREMSE"), (184.92, 473.06, 197.84, 479.48, "2361"),
                (66.96, 490.1, 116.33, 496.52, "DEICHSELPROFIL"), (117.93, 490.1, 142.28, 496.52, "GERADE"),
                (146.9, 507.14, 183.37, 513.56, "RADBREMSE"), (184.92, 507.14, 197.84, 513.56, "2361")]
        nums = [(246.17, 473.06, 265.57, 479.48, "694106"), (246.17, 507.14, 265.57, 513.56, "695298")]
        rows, held = eti.name_row(desc, nums)
        self.assertEqual(rows, [])
        self.assertEqual(sorted(h[0] for h in held), ["694106", "695298"])
        self.assertTrue(all(h[1] == "sub-heading line between the number lines" for h in held))

    def test_base_above_all_numbers_still_named(self):
        desc = [(66.96, 549.74, 119.74, 556.16, "PARALLELSTANGE"),
                (127.22, 558.26, 139.05, 564.68, "400MM"), (127.22, 566.78, 139.05, 573.2, "600MM")]
        nums = [(244.49, 558.26, 267.13, 564.68, "1656535"), (244.49, 566.78, 267.13, 573.2, "1656537")]
        rows, held = eti.name_row(desc, nums)
        self.assertEqual(held, [])
        self.assertEqual(sorted(rows), [("1656535", "PARALLELSTANGE - 400MM"), ("1656537", "PARALLELSTANGE - 600MM")])


if __name__ == "__main__":
    unittest.main()
