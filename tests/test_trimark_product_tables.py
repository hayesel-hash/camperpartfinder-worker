"""trimark_product_tables.py on word boxes copied from the TriMark Service & Replacement Parts Rev5 PDF (30 Nov 2026 upload,
page 12: 030-0175 table with a two-line "Customer / Install" cell centred on its row; prose to the right of a header)."""
import os
import sys
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import trimark_product_tables as tm  # noqa: E402


def w(x0, top, x1, text, h=11.0):
    return (x0, top, x1, top + h, text)


PAGE12 = [
    w(406.2, 503.8, 435.6, "030-0175"), w(437.7, 503.8, 467.1, "Stamped"), w(469.1, 503.8, 485.7, "Steel"),
    w(487.6, 503.8, 533.3, "Compartment"), w(535.3, 503.8, 554.0, "Latch"),
    w(385.6, 517.8, 398.9, "Part"), w(400.9, 517.8, 404.8, "#"), w(441.5, 517.8, 462.1, "Finish"),
    w(498.0, 517.8, 510.7, "Key"), w(512.6, 517.8, 530.1, "Code"), w(553.2, 517.8, 568.3, "Cam"),
    w(380.5, 531.9, 409.8, "12912-07"), w(417.8, 531.9, 437.7, "Buffed"), w(439.8, 531.9, 468.3, "Stainless"),
    w(470.3, 531.9, 486.0, "Steel"), w(503.2, 531.9, 524.9, "CH502"), w(543.6, 531.9, 563.2, "Power"),
    w(565.2, 531.9, 577.8, "lock"),
    w(380.5, 546.1, 409.8, "12937-01"), w(417.8, 546.1, 437.7, "Buffed"), w(439.8, 546.1, 468.3, "Stainless"),
    w(470.3, 546.1, 486.0, "Steel"), w(494.4, 546.1, 533.5, "Non-Locking"), w(541.7, 546.1, 550.6, "No"),
    w(552.5, 546.1, 579.9, "Camlock"),
    w(498.9, 560.2, 529.3, "Customer"),
    w(380.5, 564.1, 409.8, "15647-04"), w(417.8, 564.1, 437.7, "Buffed"), w(439.8, 564.1, 468.3, "Stainless"),
    w(470.3, 564.1, 486.0, "Steel"), w(541.7, 564.1, 550.6, "No"), w(552.5, 564.1, 579.9, "Camlock"),
    w(504.9, 567.9, 523.0, "Install"),
    w(380.5, 581.9, 409.8, "16268-08"), w(417.8, 581.9, 437.7, "Buffed"), w(439.8, 581.9, 468.3, "Stainless"),
    w(470.3, 581.9, 486.0, "Steel"), w(503.2, 581.9, 524.9, "CH508"), w(547.2, 581.9, 574.6, "Camlock"),
    # page number far below ends nothing (outside the 22 pt gap) and is not a row
    w(297.0, 760.0, 302.0, "7"),
]


class TriMarkTableTest(unittest.TestCase):
    def test_centred_columns_and_two_line_cell(self):
        rows, held = tm.read_words(PAGE12)
        self.assertEqual(held, [])
        base = "030-0175 Stamped Steel Compartment Latch - Finish: Buffed Stainless Steel, "
        self.assertEqual(rows, [
            ("12912-07", base + "Key Code: CH502, Cam: Power lock"),
            ("12937-01", base + "Key Code: Non-Locking, Cam: No Camlock"),
            ("15647-04", base + "Key Code: Customer Install, Cam: No Camlock"),
            ("16268-08", base + "Key Code: CH508, Cam: Camlock")])

    def test_table_without_product_line_is_held(self):
        rows, held = tm.read_words([x for x in PAGE12 if x[1] > 510])
        self.assertEqual(rows, [])
        self.assertEqual(held[0][1], "no product line above the table")


if __name__ == "__main__":
    unittest.main()
