import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "aftermarket_pdf"))

from dexter_seal_xref import NOXREF, pass_b, rows_from  # noqa: E402

TEXT = """Seal Replacement & Cross Reference Chart
Dexter
Service Kit No.
National
NOK
Chicago Rawhide
010-001-00
–
440972
AF7172-E1
–
001-003-00
–
441319
AF8426-E0
–
010-041-00
–
NO CROSS REFERENCE
010-010-00
K71-304-00
470972
AD8717-E0
21352
www.dexteraxle.com
"""


def test_text_order_counts_no_cross_reference_as_three_cells():
    cells = pass_b(TEXT)
    assert [c["Dexter"] for c in cells] == ["010-001-00", "001-003-00", "010-041-00", "010-010-00"]
    assert cells[2]["National"] == NOXREF and cells[2]["Chicago Rawhide"] == NOXREF
    assert cells[3]["Kit"] == "K71-304-00" and cells[3]["Chicago Rawhide"] == "21352"


def test_rows_skip_dashes_and_hold_off_pattern_numbers():
    rows, holds = rows_from(pass_b(TEXT))
    assert {"dexter": "010-001-00", "kit": None, "maker": "NOK", "number": "AF7172-E1"} in rows
    assert {"dexter": "010-010-00", "kit": "K71-304-00", "maker": "Chicago Rawhide", "number": "21352"} in rows
    assert not any(r["dexter"] == "010-041-00" for r in rows)
    assert len(rows) == 5
    assert {h["dexter"] for h in holds} == {"001-003-00"} and len(holds) == 2
