"""Regression test for roadmaster_components.py (29 Nov 2026 :49 Drive intake) from the real pymupdf word boxes of the
Roadmaster Falcon All Terrain (852481-31 p11) and Sterling All Terrain (853326-35 p12) components pages: leader dots glued
to the number and to the word before it, callout-less sub-entries (driver's / passenger side, safety cable pair / each),
"Qty N......" prefixes, a clipped printed line (Falcon item 6), sub-callouts vs continuation lines that start with "6a",
NOT SHOWN / AVAILABLE OPTIONAL EQUIPMENT headings, and the body text "part number" that is not the table header."""
import json, os, sys, unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts", "aftermarket_pdf"))
import roadmaster_components as rc

FIX = json.load(open(os.path.join(HERE, "fixtures", "roadmaster_components_words.json")))


def rows(name):
    p = FIX[name]
    W = [tuple(w) for w in p["words"]]
    mid = p["width"] / 2
    r, notes, clipped = rc.assemble(rc.lines_from(W, mid, rc.header_tops(W, mid)))
    return {x["number"]: x for x in r}, notes, clipped


class TestRoadmaster(unittest.TestCase):
    def test_falcon(self):
        r, notes, clipped = rows("falcon_p11")
        self.assertEqual(len(r), 18)
        self.assertEqual(r["910029"]["description"], "base pin, cable and linch pin (two each; color-coded blue)")
        self.assertEqual(r["910003-45"]["description"], "All Terrain handle repair kit")
        self.assertEqual(clipped, ["910003-45"])
        self.assertEqual(r["910011C"]["description"], "yoke (color-coded red) - replacement guard/yoke combo")
        self.assertEqual(r["910021-12"]["description"], "inner/outer arm assembly, complete (color-coded green) - driver's side")
        self.assertEqual(r["910021-22"]["description"], "inner/outer arm assembly, complete (color-coded green) - passenger side")
        self.assertEqual(r["A006405"]["description"], "finger guard (one; color-coded black)")
        self.assertEqual(r["B001353"]["callout"], "10a")

    def test_sterling(self):
        r, notes, clipped = rows("sterling_p12")
        self.assertEqual(len(r), 32)
        self.assertEqual(r["910520"]["callout"], "6")  # "6a and 6b sold separately)" is a continuation, not item 6a
        self.assertIn("6a and 6b sold separately", r["910520"]["description"])
        self.assertEqual(r["910028"]["callout"], "6a")
        self.assertEqual(r["350190-20"]["description"], "¾\" x 4¾\" bolt")
        self.assertEqual(r["674"]["description"], "safety cable - pair")
        self.assertEqual(r["910676"]["description"], "safety cable - each")
        self.assertEqual(r["910049"]["section"], "AVAILABLE OPTIONAL EQUIPMENT")
        self.assertEqual(r["910031"]["section"], "NOT SHOWN")
        self.assertNotIn("200680-00", r)
        self.assertTrue(any("200680-00" in n["text"] for n in notes))


if __name__ == "__main__":
    unittest.main()
