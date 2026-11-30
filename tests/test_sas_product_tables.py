"""sas_product_tables.py on synthetic word boxes shaped like the SAS Security Products 2024/25 catalogue
(split 018-034 p12 FORT table, split 035-068 p3 eyelocks with a centred Model header, p13 wrapped security-post row,
018-034 p6 merged model cells, 035-068 p14 tick-column twins); codes and texts copied from the PDFs."""
import os
import sys
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import sas_product_tables as sas  # noqa: E402


def w(x, top, text, h=13.5, width=None):
    return (x, top, x + (width if width is not None else 5.2 * len(text)), top + h, text)


def words(x, top, text):
    out = []
    for t in text.split():
        out.append(w(x, top, t)); x = out[-1][2] + 3.5
    return out


class SasProductTablesTest(unittest.TestCase):
    def test_one_line_header_rows(self):
        W = [w(35, 501, "Product", width=44), w(82.5, 501, "Code", width=27.7), w(120, 501, "Model"), w(351, 501, "Secure"), w(393, 501, "Unhitched")]
        W += [w(34, 517, "2110761", width=44.5)] + words(122.6, 517, "FORT Hitchlock")
        W += [w(34, 533, "2110762", width=44.5)] + words(122.6, 533, "FORT Hitchlock - Keyed Alike")
        rows, held = sas.read_page(W, 595)
        self.assertEqual(rows, [("2110761", "FORT Hitchlock"), ("2110762", "FORT Hitchlock - Keyed Alike")])
        self.assertEqual(held, [])

    def test_centred_model_header_and_far_value_column(self):
        # "Model" header centred in its column; the "Fits" values stand far right of the model text
        W = [w(30, 240, "Product"), w(30, 252, "Code"), w(150, 246, "Model"), w(250, 240, "Fits"), w(250, 252, "Unhitched"),
             w(380, 246, "Fits")]
        W += [w(30, 270, "2711721", width=44)] + words(85, 270, "HD BOX EYELOCK") + words(360, 278, "Most Towing")
        W += [w(30, 286, "2711722", width=44)] + words(85, 286, "HD BOX EYELOCK, Keyed Alike")
        rows, held = sas.read_page(W, 595)
        self.assertEqual(rows, [("2711721", "HD BOX EYELOCK"), ("2711722", "HD BOX EYELOCK, Keyed Alike")])

    def test_wrapped_row_and_next_column_bleed(self):
        W = [w(30, 300, "Product"), w(30, 310, "Code"), w(92, 305, "Description"), w(470, 305, "Dimensions")]
        W += [w(30, 330, "6311075", width=44)] + words(92, 330, "HD REMOVABLE SECURITY POST, with ground Socket") \
            + words(423, 338, "800mm above ground")
        W += [w(30, 352, "6311076", width=44)] + words(92, 346, "HD REMOVABLE SECURITY POST, with ground socket") \
            + words(92, 358, "- Keyed Alike")
        rows, held = sas.read_page(W, 595)
        self.assertEqual(rows, [("6311075", "HD REMOVABLE SECURITY POST, with ground Socket"),
                                ("6311076", "HD REMOVABLE SECURITY POST, with ground socket - Keyed Alike")])

    def test_merged_model_cells_hold_the_table(self):
        W = [w(30, 300, "Product"), w(30, 310, "Code"), w(90, 300, "Set"), w(90, 310, "Quantity"), w(150, 305, "Model"),
             w(380, 305, "Seat")]
        W += [w(30, 330, "1812187", width=44), w(110, 330, "2"), w(30, 345, "1814187", width=44), w(110, 345, "4")]
        W += words(150, 337.5, "Locking Wheel Bolts")
        rows, held = sas.read_page(W, 595)
        self.assertEqual(rows, [])
        self.assertTrue(all("merged" in h[1] for h in held) and len(held) == 2)

    def test_tick_column_twins_and_fitted_to(self):
        W = [w(30, 300, "Product"), w(30, 310, "Code"), w(90, 305, "Model"), w(380, 300, "For"), w(380, 310, "Garage")]
        W += [w(30, 330, "9610013", width=44)] + words(90, 330, "Bolt Down Plate Only")
        W += [w(30, 345, "9610023", width=44)] + words(90, 345, "Bolt Down Plate Only")
        rows, held = sas.read_page(W, 595)
        self.assertEqual(rows, [])
        self.assertEqual({h[0] for h in held}, {"9610013", "9610023"})
        F = [w(20, 300, "Fitted"), w(20, 310, "to"), w(150, 300, "Product"), w(150, 310, "Code"), w(210, 305, "Model")]
        F += [w(150, 330, "9006113", width=44)] + words(210, 330, "Lock with 3 keys")
        rows, held = sas.read_page(F, 595)
        self.assertEqual(rows, [])
        self.assertEqual(held[0][1], "fitted-to group label not read")
        # with the cell rules (split 035-068 p31): label lines between the rules above and below the row
        F2 = [w(34, 115, "Fitted"), w(70, 115, "to"), w(248, 115, "Picture"), w(323, 110, "Product", width=36),
              w(323, 120, "Code", width=24), w(379, 115, "Model")]
        F2 += words(34, 140, "FORT HITCHLOCKS") + words(34, 156, "(excluding FORT 2 GOLD)")
        F2 += [w(323, 140, "9006113", width=44)] + words(379, 140, "Lock with 3 keys")
        F2 += [w(323, 158, "9006213", width=44)] + words(379, 158, "Lock with 3 keys - Keyed Alike")
        F2 += words(34, 178, "FORT 2 GOLD HITCHLOCK") + [w(323, 178, "9003113", width=44)] + words(379, 178, "Lock with 3 Keys")
        rules = [(135.5, 28.3, 216.9), (174.0, 28.3, 216.9), (195.0, 28.3, 216.9)]
        rows, held = sas.read_page(F2, 595, rules=rules)
        self.assertEqual(rows, [("9006113", "Lock with 3 keys [fitted to: FORT HITCHLOCKS (excluding FORT 2 GOLD)]"),
                                ("9006213", "Lock with 3 keys - Keyed Alike [fitted to: FORT HITCHLOCKS (excluding FORT 2 GOLD)]"),
                                ("9003113", "Lock with 3 Keys [fitted to: FORT 2 GOLD HITCHLOCK]")])


if __name__ == "__main__":
    unittest.main()
