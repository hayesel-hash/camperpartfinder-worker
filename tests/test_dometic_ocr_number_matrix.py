import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
from dometic_ocr_number_matrix import to_parts  # noqa: E402

M = ["59516.501", "59516.506", "59516.601", "59516.606"]


def test_same_number_everywhere_has_no_model_note():
    p = to_parts(M, [{"index": "1", "description": "Screw, shoulder (2 req.)", "cells": ["3102834.003"] * 4}])
    assert p == [{"index": "1", "number": "3102834.003", "description": "Screw, shoulder (2 req.)"}]


def test_per_model_numbers_and_notes_dashes():
    rows = [{"index": "12", "description": "Cover, terminal",
             "cells": ["3102548.009", "3102548.009", "3103799.007", "3103799.007"]},
            {"index": "14", "description": "Nut, terminal cover", "cells": ["3102550.005", "3102550.005", "-", "-"]},
            {"index": "39", "description": "Bracket, basepan side",
             "cells": ["See NOTE 4", "3103930.008", "See NOTE 4", "3103930.008"]},
            {"index": "18", "description": "Tube, capillary (2 req.) *",
             "cells": ["3100245.343", "3100245.343", "3100245.426*", "3100245.426*"]}]
    got = {p["number"]: p["description"] for p in to_parts(M, rows)}
    assert got["3102548.009"] == "Cover, terminal [applies to: 59516.501, 59516.506]"
    assert got["3103799.007"] == "Cover, terminal [applies to: 59516.601, 59516.606]"
    assert got["3102550.005"] == "Nut, terminal cover [applies to: 59516.501, 59516.506]"
    assert got["3103930.008"] == "Bracket, basepan side [applies to: 59516.506, 59516.606]"
    assert got["3100245.426"].startswith("Tube, capillary (2 req.) * (number printed with *)")
    assert "See NOTE 4" not in got
