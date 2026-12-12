"""Pure-function tests for scripts/aftermarket_pdf/whale_service_kit_list.py (synthetic word boxes, no maker content)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import whale_service_kit_list as wk  # noqa: E402


def line(x, y, text, step=30):
    return [(x + step * i, y, t) for i, t in enumerate(text.split())]


def test_title_with_indented_continuation_stops_at_contains():
    words = (line(20, 100, "AB1234") + line(65, 100, "Pump Head")
             + line(65, 111, "(for Model X)")
             + line(20, 122, "Contains") + line(65, 122, "1 Seal")
             + line(65, 133, "2 Valves"))
    assert wk.entries_from_words(words) == [("AB1234", "Pump Head (for Model X)", "1 Seal")]


def test_two_columns_and_mid_line_code_ignored():
    words = (line(20, 50, "Plate available AB1203")          # code mid-line: not an entry
             + line(300, 50, "AB1202") + line(345, 50, "Extension Cable")
             + line(500, 50, "CD6510BR") + line(545, 50, "End Cap"))
    got = wk.entries_from_words(words)
    assert ("AB1202", "Extension Cable", "") in got
    assert ("CD6510BR", "End Cap", "") in got
    assert all(c != "AB1203" for c, _, _ in got)


def test_heading_at_column_edge_ends_entry():
    words = (line(20, 100, "AB1111") + line(65, 100, "Kit One")
             + line(20, 111, "Manual Pump Kits"))
    assert wk.entries_from_words(words) == [("AB1111", "Kit One", "")]


def test_compare_holds_two_titles_and_disagreements_and_names_shared_titles():
    a = [(1, "RT9000", "Kit A", ""), (1, "RT9000", "Kit B", ""), (1, "EM1", "Mains", "Hose"),
         (1, "EM2", "Mains", "Adaptor"), (1, "AS1", "Only A", "")]
    b = [(1, "RT9000", "Kit A", ""), (1, "RT9000", "Kit B", ""), (1, "EM1", "Mains", "Hose"),
         (1, "EM2", "Mains", "Adaptor")]
    keep, held, disagree = wk.compare(a, b)
    assert held == ["RT9000"]
    assert disagree == [(1, "AS1", "Only A", "")]
    assert keep == [(1, "EM1", "Mains - Hose"), (1, "EM2", "Mains - Adaptor")]
