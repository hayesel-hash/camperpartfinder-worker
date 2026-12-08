"""webasto_dbw_list.read_page on real word boxes of the Webasto Air Top 2000 S list 70958G, pdf p10 (Electrical parts):
digit-group numbers joined (828 19B -> 82819B), the A/N flag kept out of the number, English = the Description line on
the number's line, remarks ("wahlweise zu Pos. 7", preset-time notes) hold the row, both word layers agree."""
import json, os, sys, unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import webasto_dbw_list as wd

FX = json.load(open(os.path.join(HERE, "fixtures", "webasto_dbw_p10_words.json")))


def page(k):
    return wd.read_page([tuple(w) for w in FX["words_" + k]], FX["height_" + k])


class WebastoDbwListTest(unittest.TestCase):
    def test_rows(self):
        ra, ha, heads = page("a")
        rb, hb, _ = page("b")
        self.assertEqual([wd.key(r) for r in ra], [wd.key(r) for r in rb])
        by = {r["number"]: r for r in ra}
        self.assertEqual(by["82819B"]["en"], "heater control")
        self.assertEqual(by["82819B"]["printed"], "828 19B")
        self.assertEqual(by["82786D"]["en"], "dosing pump")          # "A" in the A/N column is not part of the number
        self.assertEqual(by["82786D"]["de_text"], "Dosierpumpe 12 V ohne Dämpfer")
        self.assertEqual(by["21499A"]["de_text"], "Schelle Ø 35")
        self.assertEqual(heads[0][1], "Electrical parts")
        held = {h["number"]: h["reason"] for h in ha}
        self.assertTrue(held["255149"].startswith("remarks printed"))
        self.assertTrue(held["82774A"].startswith("remarks printed"))
        self.assertNotIn("82774A", by)


if __name__ == "__main__":
    unittest.main()
