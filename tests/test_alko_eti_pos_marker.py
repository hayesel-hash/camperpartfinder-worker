"""ETI 811050 (7 Dec 2026 ~10:00 scheduled intake): Pos 24*, 25*, 26* carry a footnote marker in the Pos cell
("* nicht bei drehbarer Ausführung").  name_row() must hold such a row like a marker in the description; a plain Pos
number keeps the row."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import alko_eti_sheet as eti


def w(x0, x1, text, y0=560.0, y1=568.0):
    return (x0, y0, x1, y1, text)


class PosCellMarker(unittest.TestCase):
    desc = [w(520.0, 545.0, "Scheibe"), w(547.0, 565.0, "A8,4"), w(567.0, 585.0, "DIN"), w(587.0, 605.0, "6798"),
            w(607.0, 622.0, "A3C")]
    num = [w(760.0, 790.0, "703466")]

    def test_marker_glued_to_pos(self):
        rows, held = eti.name_row(self.desc, self.num, [w(470.0, 482.0, "24*")])
        self.assertEqual(rows, [])
        self.assertEqual([(h[0], h[1]) for h in held], [("703466", "footnote marker in the Pos cell")])

    def test_separate_marker_word(self):
        rows, held = eti.name_row(self.desc, self.num, [w(470.0, 478.0, "24"), w(479.0, 482.0, "+")])
        self.assertEqual(rows, [])

    def test_plain_pos_kept(self):
        rows, held = eti.name_row(self.desc, self.num, [w(470.0, 478.0, "23")])
        self.assertEqual(rows, [("703466", "Scheibe A8,4 DIN 6798 A3C")])
        self.assertEqual(held, [])

    def test_no_pos_words_default(self):
        rows, _ = eti.name_row(self.desc, self.num)
        self.assertEqual(rows, [("703466", "Scheibe A8,4 DIN 6798 A3C")])


if __name__ == "__main__":
    unittest.main()
