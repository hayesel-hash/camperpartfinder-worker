import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import lippert_catalogue_tables as L


def test_part_label_own_numbers_and_variants():
    assert L.part_label("Part #") == ""
    assert L.part_label("Kit #") == ""
    assert L.part_label("Black #") == "black"
    assert L.part_label("10-Pack #") == "10-pack"
    assert L.part_label("Retail Clamshell #") == "retail clamshell"


def test_part_label_other_numbering_is_not_a_part():
    for h in ("Industry #", "Bearing Kit #", "Stabilization Bar #", "Switch Kit #", "Cartridge Replacement #", "OEM #",
              "Suggested Nut #", "Suggested Idler Hub #", "Race Industry #", "Seal #", "Item #", "t #", "Description",
              "Part#"):
        assert L.part_label(h) is None, h


def test_groups_of_splits_side_by_side_tables():
    hdr = ["Item #", "Part #", "Description", "", "Item #", "Part #", "Description"]
    assert L.groups_of(hdr) == [[0, 1, 2, 3], [4, 5, 6]]
    assert L.groups_of(["Part #", "Description", "Dimensions"]) == [[0, 1, 2]]


def test_heading_for_picks_nearest_heading_above_and_overlapping():
    groups = [[35, 18, 250, 63, "REPLACEMENT AXLE AP KITS & COMPONENTS"], [35, 460, 177, 505, "REPLACEMENT SHACKLE LINKS"],
              [300, 18, 500, 45, "OTHER COLUMN"]]
    assert L.heading_for(groups, (36, 586, 366, 680)) == "REPLACEMENT SHACKLE LINKS"
    assert L.heading_for(groups, (36, 308, 366, 428)) == "REPLACEMENT AXLE AP KITS & COMPONENTS"
    assert L.heading_for(groups, (36, 10, 366, 15)) == ""


def test_eu2026_join_header_rows_carries_group_label():
    top = ["Yellow Clamp #", "Green Clamp #", "Blue Clamp #", "Wall Aperture", "", "", "", "Wall Thickness"]
    present = [True, True, True, True, False, False, True, True]
    sub = ["", "", "", "H", "W", "Radius", "", ""]
    assert L.join_header_rows(top, present, sub) == ["Yellow Clamp #", "Green Clamp #", "Blue Clamp #", "Wall Aperture H",
                                                     "Wall Aperture W", "Wall Aperture Radius", "", "Wall Thickness"]


def test_eu2026_heading_fonts_and_footnote():
    L.EU2026 = True
    try:
        assert L.is_heading_span({"size": 26.0, "font": "DINOT-Bold"})
        assert not L.is_heading_span({"size": 35.0, "font": "DINOT-Black"})  # section banner ("ACCESSORIES")
        assert not L.is_heading_span({"size": 15.0, "font": "DINOT-Bold"})   # subtitle line

        class P:
            def __init__(self, t):
                self.t = t

            def get_text(self):
                return self.t
        assert L.footnote(P("PIUMA\n2023039866*\n* Opal white inner acrylic sheet provides privacy\n")) == \
            "Opal white inner acrylic sheet provides privacy"
        assert L.footnote(P("* one note\n* another note\n")) is None
    finally:
        L.EU2026 = False
    assert L.is_heading_span({"size": 19.0, "font": "DINOT-Black"})
