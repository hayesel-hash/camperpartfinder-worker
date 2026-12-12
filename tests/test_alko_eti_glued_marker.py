"""ETI 811040 Rev B (6 Dec ~15:00 scheduled intake, michael-claude-2026-12-06-1500): the footnote marker "**" (sheet note
"einschl. Gasfeder, Abreißseil und Abreißring") is glued to the last description word ("ABREISSEIL**"), so MARK (whole-word
markers only) missed it and the row was loaded.  GLUED_MARK holds such rows too.  Word boxes as on the real sheet (pymupdf)."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import alko_eti_sheet as eti


class GluedMarker(unittest.TestCase):
    def test_glued_double_asterisk_holds(self):
        desc = [(96.0, 791.93, 182.72, 804.29, "HANDBREMSHEBEL"), (185.28, 791.93, 202.28, 804.29, "KPL"),
                (204.84, 791.93, 220.18, 804.29, "MIT"), (222.6, 791.93, 282.14, 804.29, "ABREISSEIL**")]
        nums = [(346.2, 791.25, 379.34, 804.94, "220096")]
        rows, held = eti.name_row(desc, nums)
        self.assertEqual(rows, [])
        self.assertEqual([h[:2] for h in held], [("220096", "footnote marker or text in the number cell")])

    def test_plain_name_still_loads(self):
        desc = [(96.0, 791.93, 182.72, 804.29, "HANDBREMSHEBEL"), (185.28, 791.93, 202.28, 804.29, "KPL"),
                (204.84, 791.93, 220.18, 804.29, "MIT"), (222.6, 791.93, 282.14, 804.29, "ABREISSEIL")]
        nums = [(346.2, 791.25, 379.34, 804.94, "220096")]
        rows, held = eti.name_row(desc, nums)
        self.assertEqual(held, [])
        self.assertEqual(rows, [("220096", "HANDBREMSHEBEL KPL MIT ABREISSEIL")])

    def test_lone_asterisk_word_not_glued(self):
        self.assertIsNone(eti.GLUED_MARK.search("**"))
        self.assertIsNotNone(eti.GLUED_MARK.search("Pos.*"))


if __name__ == "__main__":
    unittest.main()
