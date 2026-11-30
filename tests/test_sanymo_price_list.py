"""sanymo_price_list.py on synthetic word boxes shaped like the SANYMO "PRICE LIST 2024/25" pages of the VADAC
"Product catalog 2024/25" uploaded 30 Nov 2026 (header row, bold group headings, two-text code, product-page conflict);
coordinates and numbers copied from the PDF (page 14)."""
import os
import sys
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import sanymo_price_list as spl  # noqa: E402


def w(x, top, text, h=16, width=None):
    return (x, top, x + (width or 6.0 * len(text)), top + h, text)


def price_page(rows):
    ws = [w(178, 60, "PRICE"), w(248, 60, "LIST"), w(300, 60, "2024/25"),
          w(67, 119, "Product"), w(334, 119, "Article", width=48), w(386, 119, "Code"), w(457, 119, "Retail"),
          w(503, 119, "Price")]
    for top, kind, *rest in rows:
        if kind == "head":
            x = 67
            for t in rest[0].split():
                ws.append(w(x, top, t)); x += 6.0 * len(t) + 4
        else:
            prod, code, price = rest
            x = 67
            for t in prod.split():
                ws.append(w(x, top, t)); x += 6.0 * len(t) + 4
            ws += [w(344, top, code, width=47), w(467, top, "€", width=7), w(477, top, price)]
    return ws


class PriceListTest(unittest.TestCase):
    def test_rows_and_headings(self):
        ws = price_page([(150, "head", "Water Heaters"), (170, "row", "SANYMO XB-3 combi boiler", "3408332", "299"),
                         (190, "row", "SANYMO XB-6 boiler", "3408361", "249"), (250, "head", "Submersible pumps"),
                         (270, "row", "SANYMO SP-12", "6010120", "19")])
        self.assertEqual(spl.read_price_page(ws), [("3408332", "SANYMO XB-3 combi boiler", "Water Heaters"),
                                                   ("3408361", "SANYMO XB-6 boiler", "Water Heaters"),
                                                   ("6010120", "SANYMO SP-12", "Submersible pumps")])

    def test_two_texts_and_product_page_conflict_are_held(self):
        p14 = price_page([(450, "head", "Pressure pump systems"), (470, "row", "SANYMO XP-12", "6020020", "129"),
                          (510, "head", "Water purification"), (530, "row", "SANYMO3", "6030100", "199")])
        p15 = price_page([(330, "head", "Quick connectors"), (350, "row", "SANYMO AquaSnap DWP-3", "6030030", "7,90"),
                          (390, "row", "SANYMO AquaSnap DWP-10", "6030100", "25,90")])
        p7 = [w(60, 50, "PRESSURE"), w(140, 50, "PUMP"), w(200, 50, "SYSTEM"), w(60, 300, "The"), w(90, 300, "XP-12"),
              w(140, 300, "is"), w(60, 700, "Article"), w(110, 700, "Code:"), w(150, 700, "6020120")]
        keep, held = spl.assemble([p7, p14, p15])
        self.assertEqual([r[1] for r in keep], ["6030030"])
        reasons = {(h["number"], h["text"]): h["reason"] for h in held}
        self.assertIn("vs catalogue page 1", reasons[("6020020", "SANYMO XP-12")])
        self.assertEqual(reasons[("6030100", "SANYMO3")], "code printed with two product texts")
        self.assertEqual(reasons[("6030100", "SANYMO AquaSnap DWP-10")], "code printed with two product texts")

    def test_page_naming_several_models_is_not_checked(self):
        p14 = price_page([(270, "row", "SANYMO SP-12", "6010120", "19"), (330, "row", "SANYMO SP-21", "6010210", "39")])
        p5 = [w(60, 100, "SP-12"), w(120, 100, "SP-15"), w(180, 100, "SP-21"), w(60, 700, "Article"),
              w(110, 700, "Code:"), w(150, 700, "6010210")]
        keep, held = spl.assemble([p5, p14])
        self.assertEqual([r[1] for r in keep], ["6010120", "6010210"])
        self.assertEqual(held, [])


if __name__ == "__main__":
    unittest.main()
