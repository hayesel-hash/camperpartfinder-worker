"""ETI 811406 Rev B (6 Dec ~15:30 scheduled intake, michael-claude-2026-12-06-1530): pdfplumber find_tables returns the left
table as 2 cells (Pos | Bezeichnung) and drops the Material-Nr. column, so pass B read 5 of 25 rows.  _add_missing_num_col
adds the number column from pdfplumber's vertical edges.  Geometry as on the real sheet (pdfplumber coordinates)."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import alko_eti_sheet as eti

HDR = eti._Row([(37.39, 421.6, 72.8, 431.96), (72.8, 421.6, 222.92, 431.96)])
BODY = eti._Row([(37.39, 431.96, 72.8, 452.6), (72.8, 431.96, 222.92, 452.6)])
LAST = eti._Row([(37.39, 669.0, 72.8, 689.94), (72.8, 669.0, 222.92, 689.94)])
WORDS = [(45.7, 423.7, 61.2, 431.0, "Pos."), (74.0, 423.7, 119.6, 431.0, "Bezeichnung"),
         (233.4, 423.7, 273.7, 431.0, "Material-Nr."), (496.4, 423.7, 536.8, 431.0, "Material-Nr.")]


def vedge(x, top=422.0, bottom=690.0):
    return {"orientation": "v", "x0": x, "top": top, "bottom": bottom}


EDGES = [vedge(36.7), vedge(69.1), vedge(223.8), vedge(224.4), vedge(282.2), vedge(282.8), vedge(299.8), vedge(545.3)]


class MissingNumberColumn(unittest.TestCase):
    def test_number_cell_added_from_edges(self):
        out = eti._add_missing_num_col([HDR, BODY, LAST], WORDS, EDGES)
        self.assertEqual([len(r.cells) for r in out], [3, 3, 3])
        x0, y0, x1, y1 = out[1].cells[2]
        self.assertAlmostEqual(x0, 222.92)
        self.assertAlmostEqual(x1, 282.2)
        self.assertEqual((y0, y1), (431.96, 452.6))

    def test_extra_rule_between_table_and_header_leaves_table(self):
        edges = EDGES + [vedge(228.0)]
        out = eti._add_missing_num_col([HDR, BODY, LAST], WORDS, edges)
        self.assertEqual([len(r.cells) for r in out], [2, 2, 2])

    def test_no_number_header_leaves_table(self):
        words = [w for w in WORDS if w[4] != "Material-Nr."]
        out = eti._add_missing_num_col([HDR, BODY, LAST], words, EDGES)
        self.assertEqual([len(r.cells) for r in out], [2, 2, 2])

    def test_right_rule_must_reach_last_row(self):
        edges = [e for e in EDGES if e["x0"] not in (282.2, 282.8, 299.8, 545.3)] + [vedge(282.2, bottom=500.0)]
        out = eti._add_missing_num_col([HDR, BODY, LAST], WORDS, edges)
        self.assertEqual([len(r.cells) for r in out], [2, 2, 2])


if __name__ == "__main__":
    unittest.main()
