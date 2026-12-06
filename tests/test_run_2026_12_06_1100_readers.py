"""Reader changed by the 6 Dec 2026 11:00 scheduled intake (michael-claude-2026-12-06-1100).

- alko_eti_sheet.join_spaced: ETI 811440 (2004 sheet, Rev A 2009) is the ruled ETI layout but prints its material numbers
  in spaced digit groups ("370 558"), so every row came out as "no number in the row".  A number-cell line made only of
  digit groups (first group 3 digits, then 2-3 digit groups, small gaps) is joined into one number; anything else on the
  line (text, a lone group, a wide gap) leaves the line unchanged.  Word geometry as on the real sheet."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import alko_eti_sheet as eti


def w(x0, x1, text, y0=612.0, y1=621.0):
    return (x0, y0, x1, y1, text)


class JoinSpaced(unittest.TestCase):
    def test_spaced_groups_become_one_number(self):
        out = eti.join_spaced([w(380.0, 393.3, "370"), w(395.8, 409.1, "558")])
        self.assertEqual([x[4] for x in out], ["370558"])
        self.assertEqual((out[0][0], out[0][2]), (380.0, 409.1))

    def test_unspaced_number_unchanged(self):
        out = eti.join_spaced([w(380.0, 409.1, "1311411")])
        self.assertEqual([x[4] for x in out], ["1311411"])

    def test_wide_gap_not_joined(self):
        out = eti.join_spaced([w(300.0, 313.3, "370"), w(395.8, 409.1, "558")])
        self.assertEqual([x[4] for x in out], ["370", "558"])

    def test_text_on_line_not_joined(self):
        out = eti.join_spaced([w(360.0, 375.0, "DIN"), w(380.0, 393.3, "370"), w(395.8, 409.1, "558")])
        self.assertEqual([x[4] for x in out], ["DIN", "370", "558"])

    def test_two_lines_joined_separately(self):
        out = eti.join_spaced([w(380.0, 393.3, "380"), w(395.8, 409.1, "487"),
                               w(380.0, 393.3, "380", 624.0, 633.0), w(395.8, 409.1, "489", 624.0, 633.0)])
        self.assertEqual(sorted(x[4] for x in out), ["380487", "380489"])

    def test_name_row_reads_spaced_number(self):
        rows, held = eti.name_row([w(110.0, 160.0, "STOßDÄMPFER")], [w(380.0, 393.3, "370"), w(395.8, 409.1, "558")])
        self.assertEqual(rows, [("370558", "STOßDÄMPFER")])
        self.assertEqual(held, [])


if __name__ == "__main__":
    unittest.main()
