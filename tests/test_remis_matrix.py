"""Synthetic geometry tests for scripts/aftermarket_pdf/remis_matrix.py (no REMIS content)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import remis_matrix as rm  # noqa: E402


def W(text, x0, top, size=8.0, white=False, h=10.0):
    return dict(text=text, x0=x0, x1=x0 + 4.5 * len(text), top=top, bottom=top + h, white=white, size=size)


def page():
    band = (40.0, 100.0, 520.0, 140.0)
    hdr = [
        W("Built", 48, 115, 9, True),
        W("Front", 200, 102, 9, True), W("(lhd)", 225, 102, 9, True),
        W("Side", 420, 102, 9, True), W("windows", 442, 102, 9, True),
        W("Plain", 130, 120, 8, True), W("A", 156, 120, 8, True),
        W("Sensor", 190, 120, 8, True), W("B", 222, 120, 8, True),
        W("Sensor", 250, 120, 8, True), W("C", 282, 120, 8, True),
        W("Left", 410, 125, 8, True), W("Right", 470, 125, 8, True),
    ]
    body = [
        W("2006", 48, 150, 9), W("-", 70, 150, 9), W("2011", 77, 150, 9),
        W("10011111", 128, 150, 9), W("-", 205, 150, 9), W("10022222", 248, 150, 9),
        W("10033333", 400, 150, 9), W("10044444", 462, 150, 9),
        W("From", 48, 180, 9), W("2014", 69, 180, 9),
        W("10055555", 128, 180, 9), W("10066666", 188, 180, 9), W("-", 270, 180, 9),
        W("10033333", 400, 180, 9), W("10044444", 462, 180, 9),
        W("Example", 40, 70, 16), W("blinds", 110, 70, 16),
    ]
    return hdr + body, [band]


def test_parents_and_rows():
    words, bands = page()
    rows, holds = rm.read_page(words, bands, 1)
    by = {}
    for r in rows:
        by.setdefault(r["number"], []).append(r)
    d = {n: rm.describe(rs)[0] for n, rs in by.items()}
    assert d["10011111"] == "Example blinds: Front (lhd) / Plain A - Built: 2006 - 2011"
    assert d["10022222"] == "Example blinds: Front (lhd) / Sensor C - Built: 2006 - 2011"
    assert d["10066666"] == "Example blinds: Front (lhd) / Sensor B - Built: From 2014"
    # one side-window blind printed in two rows keeps both rows
    assert d["10033333"] == "Example blinds: Side windows / Left - Built: 2006 - 2011; Built: From 2014"
    assert d["10044444"] == "Example blinds: Side windows / Right - Built: 2006 - 2011; Built: From 2014"
    assert not holds


def test_merged_cell_is_held():
    words, bands = page()
    words.append(W("10077777", 300, 190, 9))  # between columns: not centred under a header label
    rows, holds = rm.read_page(words, bands, 1)
    assert "10077777" not in {r["number"] for r in rows}
    assert any(h["number"] == "10077777" for h in holds)


def test_same_description_held():
    out = {"a": ([dict(number="10000001", page=1, head="H", path="P", row="R"),
                  dict(number="10000002", page=1, head="H", path="P", row="R")], []),
           "b": ([dict(number="10000001", page=1, head="H", path="P", row="R"),
                  dict(number="10000002", page=1, head="H", path="P", row="R")], [])}
    rows, differ, two, holds = rm.compare(out)
    assert rows == [] and {t["number"] for t in two} == {"10000001", "10000002"}
