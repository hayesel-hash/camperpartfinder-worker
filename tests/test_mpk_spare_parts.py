"""mpk_spare_parts.build_rows on lines shaped like MPK's GB fitting instructions (Rooflight Model 28/32/40, Nov. 2013, p7 and
VisionStar M pro 4801P, April 2012, p4): headings carried onto unnumbered sub-rows, continuation lines, indented sub-rows held."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import mpk_spare_parts as mpk

COLS = {"beige": 345.0, "white": 415.0, "grey": 487.0}


def col_of(x0, x1):
    xc = (x0 + x1) / 2
    best = min(COLS.items(), key=lambda kv: abs(kv[1] - xc))
    return best[0] if abs(best[1] - xc) <= 45 else None


class BuildRows(unittest.TestCase):
    def test_heading_subrows_and_shared_number(self):
        lines = [
            (534, [(78, 86, "1c"), (106, 158, "Replacement"), (161, 183, "dome"), (186, 210, "model"), (213, 223, "40")]),
            (548, [(106, 120, "150"), (123, 138, "cm³"), (141, 170, "air-flow"), (332, 370, "420.52VB"),
                   (403, 445, "420.52VAW"), (474, 512, "420.52VG")]),
            (570, [(78, 88, "2a"), (106, 128, "Outer"), (131, 153, "frame"), (156, 180, "model"), (183, 193, "28"),
                   (332, 365, "280.22B"), (403, 440, "----------"), (474, 512, "----------")]),
            (602, [(106, 128, "Outer"), (131, 153, "frame"), (156, 180, "model"), (183, 198, "403"), (332, 365, "400.23B")]),
            (753, [(78, 84, "6"), (106, 135, "Screws"), (138, 148, "for"), (151, 180, "handles"), (332, 360, "8000.4"),
                   (403, 431, "8000.4"), (474, 502, "8000.4")]),
        ]
        rows, held = mpk.build_rows(lines, 106, col_of, 7)
        self.assertEqual(held, [])
        self.assertIn((7, "420.52VAW", "Replacement dome model 40 - 150 cm³ air-flow (frame colour white)"), rows)
        self.assertIn((7, "280.22B", "Outer frame model 28 (frame colour beige)"), rows)
        self.assertIn((7, "400.23B", "Outer frame model 403 (frame colour beige)"), rows)
        self.assertIn((7, "8000.4", "Screws for handles (frame colour beige / white / grey)"), rows)
        self.assertEqual(len(rows), 6)

    def test_continuation_and_indented_subrow(self):
        lines = [
            (128, [(78, 84, "1"), (106, 150, "Replacement"), (153, 170, "dome"), (173, 200, "model48"),
                   (332, 365, "4801.52"), (403, 436, "4801.52")]),
            (141, [(160, 175, "with"), (178, 220, "free-air-flow"), (223, 233, "150"), (236, 250, "cm²"),
                   (322, 370, "4801.52-150"), (393, 441, "4801.52-150")]),
            (243, [(78, 88, "1c"), (106, 150, "Splint-set"), (153, 160, "in"), (163, 190, "polybag"), (335, 362, "480.19")]),
            (256, [(106, 112, "(2"), (115, 120, "X"), (123, 145, "hinge"), (148, 175, "splints)")]),
        ]
        rows, held = mpk.build_rows(lines, 106, col_of, 4)
        self.assertIn((4, "480.19", "Splint-set in polybag (2 X hinge splints) (frame colour beige)"), rows)
        self.assertEqual({h["number"] for h in held}, {"4801.52-150"})


if __name__ == "__main__":
    unittest.main()
