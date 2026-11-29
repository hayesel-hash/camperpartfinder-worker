import sys
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "aftermarket_pdf"))

from national_interchange import _cells  # noqa: E402
from timken_set_interchange import claims, pass_a, pass_b  # noqa: E402


def _timken_page():
    doc = pymupdf.open()
    page = doc.new_page(width=612, height=783)
    y = 100
    for x0 in (77, 330):
        page.insert_text((x0, y), "Timken", fontsize=7)
        page.insert_text((x0 + 36, y), "SKF", fontsize=7)
        page.insert_text((x0 + 72, y - 3), "Federal", fontsize=7)
        page.insert_text((x0 + 72, y + 4), "Mogul", fontsize=7)
        page.insert_text((x0 + 108, y), "Cone", fontsize=7)
        page.insert_text((x0 + 126, y), "/ Cup", fontsize=7)
    rows = [(77, "SET4", "BR4", "A-4", "L44649 / L44610"),
            (77, "SET12F", "NA", "NA", "LM12749F / LM12710"),
            (330, "SET48", "B42", "513006", "JRM4042-90UA1 - When depleted use 513006")]
    for i, (x0, t, s, f, c) in enumerate(rows):
        yy = y + 20 + 14 * (i % 2 if x0 == 77 else 0)
        page.insert_text((x0, yy), t, fontsize=7)
        page.insert_text((x0 + 36, yy), s, fontsize=7)
        page.insert_text((x0 + 72, yy), f, fontsize=7)
        page.insert_text((x0 + 108, yy), c, fontsize=7)
    page.insert_text((77, 300), "Timken Set Number", fontsize=7)
    page.insert_text((77, 320), "SET401", fontsize=7)
    page.insert_text((140, 320), "580 / 572", fontsize=7)
    return page


def test_timken_set_interchange_passes_agree_and_skip_milemate():
    page = _timken_page()
    a, b = pass_a(page), pass_b(page)
    assert set(a) == set(b)
    assert ("SET4", "BR4", "A-4", "L44649 / L44610") in b
    assert not any(r[0] == "SET401" for r in b)


def test_timken_claims_skip_na_cells():
    rows = [("SET4", "BR4", "A-4", "L44649 / L44610"), ("SET12F", "NA", "NA", "LM12749F / LM12710"),
            ("SET47", "BR50", "NA", "LM102949 / LM102910")]
    out = claims(rows)
    assert [(c["timken_set"], c["oem_brand"], c["oem_number"]) for c in out] == [
        ("SET4", "SKF", "BR4"), ("SET4", "Federal-Mogul", "A-4"), ("SET47", "SKF", "BR50")]


def test_national_cells_split_superscript_footnote_and_right_aligned_maker():
    c0 = 54.0
    items = [  # (x0, baseline, text, size, x1)
        (c0, 64.8, "A0383", 7.0, c0 + 20), (c0 + 55, 64.8, "CATER", 7.0, c0 + 79), (c0 + 85, 64.8, "473442", 7.0, c0 + 108),
        (c0 + 108, 62.1, "28", 5.0, c0 + 113),
        (c0, 75.5, "010-001-00", 7.0, c0 + 34), (c0 + 52, 75.5, "DEXTE", 7.0, c0 + 79), (c0 + 85, 75.5, "440972", 7.0, c0 + 108),
        (c0, 86.1, "A-1205-B-1796X", 7.0, c0 + 50), (c0 + 50.5, 86.1, "ROCKW", 7.0, c0 + 79),
        (c0 + 85, 86.1, "370166A", 7.0, c0 + 110), (c0 + 110, 83.4, "29", 5.0, c0 + 115),
    ]
    rows = _cells(items, [c0], 200.0, head_y=55.0)
    assert ("A0383", "CATER", "473442", "28") in rows
    assert ("010-001-00", "DEXTE", "440972", "") in rows
    assert ("A-1205-B-1796X", "ROCKW", "370166A", "29") in rows
