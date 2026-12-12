import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import steelpress_index_tables as m  # noqa: E402


def w(x0, y0, t, width=None, up=True, h=6.0):
    width = width if width is not None else 4.0 * len(t)
    return {"x0": x0, "y0": y0, "x1": x0 + width, "y1": y0 + h, "t": t, "up": up}


def page(extra_rows):
    words = [
        w(118, 9, "ZSK-0750"), w(170, 9, "GŁOWICE"), w(220, 9, "ZACZEPOWE"), w(270, 9, "/"), w(280, 9, "COUPLING"),
        w(88, 92, "A", 4), w(108, 92, "B", 4), w(125, 92, "ØD1", 12), w(146, 92, "ØD2", 12), w(170, 92, "C", 4),
        w(192, 92, "L", 4),
        w(214, 70, "dźwignia", 24), w(240, 70, "stalowa", 20),
        w(278, 70, "dźwignia", 24), w(304, 70, "stalowa", 20), w(280, 76, "z", 3), w(285, 76, "wbudowanym", 30),
        w(288, 82, "zamkiem", 24),
        # rotated parameter and housing text (bottom-to-top)
        w(44, 300, "D=7,2", 8, up=False, h=20), w(44, 280, "kN", 8, up=False, h=10),
        w(44, 260, "S=75", 8, up=False, h=15), w(44, 240, "kg", 8, up=False, h=8),
        w(65, 300, "STAL", 8, up=False, h=15), w(65, 285, "/", 8, up=False, h=3), w(65, 270, "STEEL", 8, up=False, h=15),
    ] + extra_rows
    hl = [(40, 560, 131), (40, 560, 400), (81, 560, 220), (81, 560, 260)]
    return {"words": words, "hl": hl, "squares": [(91.5, 238.0)], "rot_order": "t"}


def test_rows_merged_cells_square_and_lever_columns():
    rows = [
        w(89, 190, "Ø", 4), w(88, 198, "36", 8), w(105, 194, "54÷57", 14), w(127, 194, "12,5", 12),
        w(190, 194, "224", 10), w(213, 194, "ZSK-0750A-00-00", 48), w(276, 194, "ZSK-0750A-00-01", 48),
        w(86, 241, "50,5", 12), w(109, 237, "90", 7), w(127, 237, "12,5", 12), w(190, 237, "259", 10),
        w(213, 237, "ZSK-0750H-00-00", 48),
        # caption outside the INDEX columns is ignored
        w(161, 300, "ZSK-0750H-00-00", 48), w(212, 300, "+", 4), w(218, 300, "ZESTAW", 20),
    ]
    out = m.assemble(page(rows), 6)
    got = {r["number"]: r["description"] for r in out}
    assert len(out) == 3
    assert got["ZSK-0750A-00-00"] == ("Coupling head ZSK-0750, steel lever (dźwignia stalowa), steel housing; "
                                      "A Ø36 mm, B 54÷57 mm, ØD1 12,5 mm, L 224 mm; D=7,2 kN S=75 kg")
    assert got["ZSK-0750A-00-01"].startswith("Coupling head ZSK-0750, steel lever with built-in lock "
                                             "(dźwignia stalowa z wbudowanym zamkiem)")
    assert "A □50,5 mm, B 90 mm" in got["ZSK-0750H-00-00"]


def test_compare_holds_disagreeing_and_duplicate_codes():
    def r(num, desc, y, page=8):
        return {"page": page, "number": num, "description": desc, "section": "s", "y": y}

    a = [r("X-1-00-00", "d1 printed with + AD-01", 10), r("X-1-00-00", "d1", 50), r("Y-1-00-00", "dy", 60),
         r("Z-1-00-00", "dz printed with + AD-01", 70), r("Z-1-00-00", "dz", 80)]
    b = [r("X-1-00-00", "other", 10), r("Y-1-00-00", "dy", 60),
         r("Z-1-00-00", "dz printed with + AD-01", 70), r("Z-1-00-00", "dz", 80)]
    res = m.compare(a, b)
    loaded = {x["number"]: x["description"] for x in res["load"]}
    assert loaded == {"Y-1-00-00": "dy", "Z-1-00-00": "dz"}
    assert {d["key"][1] for d in res["differ"]} == {"X-1-00-00"}
