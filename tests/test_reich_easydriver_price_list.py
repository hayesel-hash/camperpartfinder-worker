"""Reich easydriver price / spare parts list: cell logic on synthetic lines shaped like page 2 (Stand Januar 2023 list;
positions copied from the PDF, 29 Nov 2026)."""
import os, sys, unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import reich_easydriver_price_list as r


def L(x0, top, text, bold=False):
    return {"x0": x0, "top": top, "text": text, "bold": bold}


class ReichPriceListTest(unittest.TestCase):
    def test_centred_numbers_take_the_title_above(self):
        lines = [L(213, 176, "Bezeichnung"),
                 L(213, 194, "Montagesatz für ALKO Reserveradträger ", True), L(151, 203, "227-1145"),
                 L(213, 203, "Verlegung des Reserveradträger um ca. 90 mm nach hinten, "), L(461, 203, "167,23"),
                 L(213, 212, "Reserveradentnahme rechts"),
                 L(213, 225, "Montagesatz für ALKO Reserveradträger, ", True), L(151, 234, "227-11452"),
                 L(213, 234, "Verlegung des Reserveradträger um ca. 90 mm nach hinten, "),
                 L(213, 243, "Reserveradentnahme links (Ausführung GB)"),
                 L(213, 227 + 230, "Umrüstsatz easydriver infinity auf integrierte Variante Hobby", True),
                 L(151, 230 + 230, "227-2162K1"), L(213, 236 + 230, "Verwendungsbereich beachten!")]
        rows, holds = r.cells(lines, 2)
        self.assertEqual(holds, [])
        self.assertEqual([x["number"] for x in rows], ["227-1145", "227-11452", "227-2162K1"])
        self.assertEqual(rows[1]["name"], "Montagesatz für ALKO Reserveradträger: Verlegung des Reserveradträger um ca. "
                                          "90 mm nach hinten, Reserveradentnahme links (Ausführung GB)")
        self.assertNotIn("167,23", rows[0]["name"])

    def test_title_with_two_numbers_is_held(self):
        lines = [L(213, 300, "Stabilisatorstange 2000", True), L(151, 305, "227-10182"), L(151, 312, "227-101823")]
        rows, holds = r.cells(lines, 2)
        self.assertEqual(rows, [])
        self.assertEqual(sorted(h["number"] for h in holds), ["227-10182", "227-101823"])


if __name__ == "__main__":
    unittest.main()
