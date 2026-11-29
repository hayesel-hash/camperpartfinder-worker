"""Synthetic-geometry tests for the AL-KO 2014 'Design / Part No.' reader and the 'Range Overview' page-title rule."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import alko_design_part_tables as dp  # noqa: E402
import alko_range_tables as rt  # noqa: E402


def it(y, x, text, bold=False):
    return (y, x, x + 6 * len(text), text, bold, [x, y - 8, x + 6 * len(text), y])


def shock_table():
    return [
        it(388.9, 47.8, "Shock absorber", True),
        it(403.1, 99.3, "Design", True), it(417.1, 99.3, "Part No.", True),
        it(403.2, 163.0, "for AL-KO axles", True), it(417.2, 163.0, "trailing link", True), it(431.2, 163.0, "tilted shaft", True),
        it(403.2, 242.5, "Single axle", True), it(431.2, 242.5, "up to", True),
        it(403.2, 347.7, "Colour", True),
        it(458.9, 99.3, "Octagon PLUS"), it(472.9, 99.3, "244 084"),
        it(458.9, 163.0, "Tailing link and"), it(472.9, 163.0, "tilted shaft"),
        it(458.9, 246.0, "900 kg"), it(458.9, 347.7, "green"), it(458.9, 484.8, "1,3"),
        it(500.6, 99.3, "Octagon"), it(507.0, 573.4, "Axles", True), it(514.6, 99.3, "COMPACT"), it(528.6, 99.3, "244 087"),
        it(500.6, 163.0, "Tailing link"), it(500.6, 242.5, "4000 kg"), it(500.6, 347.7, "black"),
    ]


def test_design_rows_name_number_and_values():
    rows = dp.tables_from(shock_table())
    assert [r["number"] for r in rows] == ["244084", "244087"]
    assert rows[0]["description"] == ("Shock absorber Octagon PLUS; for AL-KO axles trailing link tilted shaft: Tailing link and "
                                      "tilted shaft; Single axle up to: 900 kg; Colour: green")
    # the rotated page-edge tab between the name lines does not end the table; the pictogram column (1,3) is not read
    assert rows[1]["description"] == ("Shock absorber Octagon COMPACT; for AL-KO axles trailing link tilted shaft: Tailing link; "
                                      "Single axle up to: 4000 kg; Colour: black")


def test_design_table_needs_part_no_under_design():
    items = [t for t in shock_table() if t[3] != "Part No."]
    assert dp.tables_from(items) == []


def range_overview(title):
    return [
        it(371.8, 47.0, title, True),
        it(388.0, 47.0, "Part No.", True), it(388.0, 100.0, "Type", True), it(388.0, 140.0, "Load", True),
        it(402.0, 140.0, "per tan-", True), it(416.0, 140.0, "dem", True),
        it(440.0, 47.0, "244 076"), it(440.0, 100.0, "2xB 850"), it(440.0, 140.0, "1600"),
    ]


def test_range_overview_takes_page_title_and_joins_hyphenated_labels():
    rows = rt.tables_from(range_overview("Range Overview"), ("Axle PLUS braked tandem 1.600 kg – 3.500 kg", [47, 40, 300, 100]))
    assert len(rows) == 1
    assert rows[0]["description"] == "Axle PLUS braked tandem 1.600 kg – 3.500 kg; Type: 2xB 850; Load per tandem: 1600"
    assert rows[0]["title_bbox"] == [47, 40, 300, 100]


def test_range_overview_without_page_title_is_skipped():
    assert rt.tables_from(range_overview("Range Overview")) == []
    assert len(rt.tables_from(range_overview("AE VKT 90S/3 with AK 160"))) == 1
