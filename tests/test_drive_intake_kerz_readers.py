"""Unit tests for the readers added by the 28 Nov 2026 :49 Drive intake run (no maker content)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import maypole_coupling_xref as mp  # noqa: E402
import thetford_eu_cell_guard as guard  # noqa: E402
import truma_tcpdf_spare_list as tr  # noqa: E402


def test_maypole_items_keep_fitment_text_out():
    items, fit = mp.parse_items("Knott KQ7K, AL-KO AK7D, Ifor Williams P00355, Maypole unbraked trailers with 50mm drawbar")
    assert [(i["brand"], i["number"]) for i in items] == [("Knott", "KQ7K"), ("AL-KO", "AK7D"), ("Ifor Williams", "P00355")]
    assert fit == ["Maypole unbraked trailers with 50mm drawbar"]


def test_maypole_ampersand_continuation_is_marked_inherited():
    items, _ = mp.parse_items("Bradley D201, Knott BQ27, Indespension CP004 & CP240")
    assert items[-1] == {"brand": "Indespension", "number": "CP240", "inherited_brand": True}


def test_maypole_blocks_read_code_on_its_own_line():
    lines = ["PRESSED STEEL 50MM COUPLING", "Suitable for use as a replacement for: Knott KQ7K, AL-KO AK7D, Maypole trailers",
             "with 50mm drawbar", "For Drawbars", "50mm square tube", "Code (Each)", "MP80"]
    rows = mp.rows_for(lines, 4)
    assert {(r["maypole_code"], r["oem_brand"], r["oem_number"]) for r in rows} == {("MP80", "Knott", "KQ7K"), ("MP80", "AL-KO", "AK7D")}
    assert rows[0]["specs"] == {"For Drawbars": "50mm square tube"}
    assert rows[0]["statement"].endswith("Maypole trailers with 50mm drawbar")


def test_maypole_alternative_wording_is_held():
    lines = ["HEAVY DUTY CAST STEEL 50MM COUPLING", "Suitable for use as an alternative for: Bradley D201", "Code (Each) MP202"]
    (row,) = mp.rows_for(lines, 5)
    assert row["form"] == "alternative" and row["hold"]


def test_guard_subrow_pattern():
    assert guard.SUBROW.search("ExxxxDWxxxxx; Exxx#xDW0026xxxx - Exxx#xDW0042xxxx")
    assert guard.SUBROW.search("Production date: >20-08-2026")
    assert not guard.SUBROW.search("Door switch LED PCB")


class _Page:
    def __init__(self, text):
        self._t = text

    def get_text(self, kind="text"):
        return self._t


def test_truma_pass_a_rows_and_title():
    text = "\n".join(["Spare parts Combi 4 (06/2018-)", "Page 1 / 2", "07.03.2019", "Item no.", "Article no.", "Description",
                      "Quantity", "Unit", "10", "34020-00686", "Combi (E) cover kit", "1", "PC",
                      "20", "34020-65000", "Circulation air cover", "Combi (E) right", "1", "PC"])
    title, rows = tr.pass_a(_Page(text))
    assert title == "Combi 4 (06/2018-)"
    assert rows == [("10", "34020-00686", "Combi (E) cover kit"), ("20", "34020-65000", "Circulation air cover Combi (E) right")]
