import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import pymupdf  # noqa: E402
from suburban_scan_matrix import render_clean, to_lines  # noqa: E402

M = ["SW6P", "SW6PR", "SW6D"]


def test_leaders_and_dash_cells_are_erased_and_remembered():
    doc = pymupdf.open()
    page = doc.new_page(width=400, height=100)
    page.insert_text((20, 40), "Module Board " + "." * 40 + " 231741", fontsize=7)
    page.insert_text((20, 70), "Grommet", fontsize=7)
    page.insert_text((250, 70), "------", fontsize=7)
    img, spans = render_clean(page, 300, 160)
    ys = sorted(round(y / (300 / 72)) for _, _, y in spans)
    assert len(spans) == 2 and abs(ys[0] - 38) <= 3 and abs(ys[1] - 68) <= 3
    # the leader run ends before the number; the number and the words keep their ink
    s = 300 / 72
    num = page.search_for("231741")[0]
    x1 = max(x1 for x0, x1, y in spans if y < 50 * s)
    px = img.load()
    assert x1 < num.x0 * s
    assert any(px[x, y] < 128 for x in range(int(num.x0 * s), int(num.x1 * s))
               for y in range(int(num.y0 * s), int(num.y1 * s)))


def test_model_notes_and_name_conflicts():
    p22 = [{"item": "13", "description": "Front, Flue Collector", "cells": ["101659", "101660", "101661"]},
           {"item": "14", "description": "Valve, Pressure Relief", "cells": ["160926"] * 3},
           {"item": "4", "description": "Bushing, Snap 1/2\"", "cells": ["-", "-", "070270"]},
           {"item": "38", "description": "Bushing, Snap 1/2\" (2 Required)", "cells": ["-", "070270", "-"]},
           {"item": "11", "description": "Screw #8 x 3/8 Hex H.D. (Junction Box Mounting)", "cells": ["-", "121669", "-"]},
           {"item": "18", "description": "Screw #8 x 3/8 Hex HD (2 Required)", "cells": ["121669", "-", "-"]}]
    p24 = [{"item": "18", "description": "Screw 10 x 1/4", "cells": ["121577"]},
           {"item": "12", "description": "Valve, Pressure Relief", "cells": ["160926"]}]
    lines, conflicts, _ = to_lines([(22, 0, M, p22), (24, 1, ["SW6DM"], p24)])
    got = {(l.split("|")[0], l.split("|")[2]): l.split("|")[3] for l in lines}
    assert got[("22", "101659")] == "Front, Flue Collector [applies to: SW6P]"
    assert got[("22", "160926")] == "Valve, Pressure Relief"
    assert got[("22", "070270")] == 'Bushing, Snap 1/2" [applies to: SW6PR, SW6D]'
    assert got[("24", "121577")] == "Screw 10 x 1/4"
    assert conflicts == ["121669"] and ("22", "121669") not in got
