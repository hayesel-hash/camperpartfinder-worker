"""AL-KO readers for the former BPW Fahrzeugtechnik range (29 Nov 2026): number shapes and same-baseline pairing on
synthetic word boxes shaped like the ETI 827007 sheet and supplement printed pp 22 / 54 (numbers copied from the PDFs)."""
import os, sys, unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import alko_bpw_reference_pairs as rp
import alko_eti_parts_list as eti


class EtiNumberShapesTest(unittest.TestCase):
    def test_material_and_bracketed_sach_numbers(self):
        self.assertTrue(eti.MAT.match("1860759"))
        self.assertTrue(eti.MAT.match("705389"))
        self.assertEqual(eti.SACH.match("(02.1801.59.10)").group(1), "02.1801.59.10")
        self.assertEqual(eti.SACH.match("(03.320.10.02.0)").group(1), "03.320.10.02.0")
        self.assertIsNone(eti.SACH.match("02.1801.59.10"))  # brackets are part of the printed form

    def test_bare_sach_number_and_english_headers(self):
        # 30 Nov: ETI 827090 prints the Sach-Nr. without brackets; English sheets use Item / Description / (Part-No.
        self.assertEqual(eti.sach("02.5022.06.13"), "02.5022.06.13")
        self.assertEqual(eti.sach("(03.302.21.75.0)"), "03.302.21.75.0")
        self.assertIsNone(eti.sach("1860821"))
        self.assertIsNone(eti.sach("-"))
        self.assertIn("Item", eti.POS_HEAD)
        self.assertIn("Description", eti.DESC_HEAD)
        self.assertIn("(Part-No.", eti.NUM_HEAD)

    def test_item_numbers_with_letter(self):
        self.assertTrue(eti.POSNUM.match("448a"))
        self.assertTrue(eti.POSNUM.match("13a"))
        self.assertEqual(eti._pos("55a"), "55a")
        self.assertEqual(eti._pos("441"), 441)
        self.assertIsNone(eti.POSNUM.match("444 / 444a"))

    def test_replacement_note(self):
        m = eti.REPL.search("KUGELKUPPLUNG ZKB 1,0-1-A (ERSATZ DURCH POS.1)")
        self.assertEqual(m.group(1), "1")


class ReferencePairsTest(unittest.TestCase):
    def test_same_baseline_pair(self):
        # printed p22: "bis 1200 ZOV 1,2-1.1 B 4021617 47.23.403.010 Ø 82,5 ..."
        words = [(82, 464.3, 95, 472.3, "ZOV"), (141.7, 464.3, 169.7, 472.3, "4021617"),
                 (189.9, 464.3, 235.9, 472.3, "47.23.403.010"), (249, 464.3, 254, 472.3, "Ø")]
        pairs = rp._pairs(words)
        self.assertEqual([(b[4], r[4]) for b, r in pairs], [("4021617", "47.23.403.010")])

    def test_four_pairs_on_one_axle_line(self):
        # printed p54: one pair per wheel-connection column -> four pairs on the line (held by the caller)
        y0, y1 = 630.0, 636.0
        words = []
        for x, b, r in ((45, "4012705", "46.16.382.010"), (136, "4012713", "46.16.382.030"),
                        (226, "4012717", "46.16.382.050"), (317, "4021020", "46.16.382.070")):
            words += [(x, y0, x + 28, y1, b), (x + 37, y0, x + 83, y1, r)]
        self.assertEqual(len(rp._pairs(words)), 4)

    def test_reference_without_order_number_is_not_paired(self):
        words = [(100, 10, 128, 16, "1430"), (137, 10, 183, 16, "46.16.382.010")]
        self.assertEqual(rp._pairs(words), [])

    def test_order_number_on_another_line_is_not_paired(self):
        words = [(45, 10, 73, 16, "4012705"), (82, 30, 128, 36, "46.16.382.010")]
        self.assertEqual(rp._pairs(words), [])


if __name__ == "__main__":
    unittest.main()
