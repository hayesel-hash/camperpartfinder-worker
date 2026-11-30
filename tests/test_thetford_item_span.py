"""thetford_eu_spare_list.item_span (30 Nov 2026): a kit cell's item numbers are written as a range only when they run on
without a gap; T1156E 0724 prints "28" and "35" in the freezer-door cell, which must not read as items 28-35."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
from thetford_eu_spare_list import item_span


class ItemSpan(unittest.TestCase):
    def test_spans(self):
        self.assertEqual(item_span([]), "no item number")
        self.assertEqual(item_span(["7"]), "item 7")
        self.assertEqual(item_span(["30", "31", "32", "33", "34"]), "items 30-34")
        self.assertEqual(item_span(["28", "35"]), "items 28, 35")
        self.assertEqual(item_span(["3a", "3b"]), "items 3a, 3b")


if __name__ == "__main__":
    unittest.main()
