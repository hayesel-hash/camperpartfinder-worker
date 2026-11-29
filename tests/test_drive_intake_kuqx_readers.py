"""Unit tests for the readers added by the 29 Nov 2026 15:49 Drive intake run (no maker content: synthetic word boxes
only)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))

import truma_southdowns_catalogue as sd  # noqa: E402
import truma_uk_price_list_1999 as pl  # noqa: E402


def test_southdowns_catalogue_rows():
    # (x0, x1, bottom, text, font)
    items = [
        (135, 165, 144, "11111-01", "Univers-Light"),
        (191, 240, 144, "Heater X 1, ", "Univers-Bold"),
        (249, 330, 144, "30 mbar, with ignitor, ", "Univers-Light"),
        (191, 330, 153, "continuation line", "Univers-Light"),
        (398, 420, 147, "811111", "Agenda-Bold"),          # distributor stock number: never read
        (135, 165, 224, "22222-00100", "Univers-Light"),
        (191, 220, 224, "Front case, ", "Univers-Bold"),
        (229, 260, 224, "brown", "Univers-Light"),
        (135, 165, 300, "33333-01", "Univers-Light"),        # no bold word on the baseline: running text, not a row
        (191, 260, 300, "see page 12", "Univers-Light"),
        (60, 90, 320, "44444-01", "Univers-Light"),          # outside the Part no. column
        (191, 230, 320, "Other", "Univers-Bold"),
    ]
    assert sd._rows(items) == [("11111-01", "Heater X 1, 30 mbar, with ignitor"), ("22222-00100", "Front case, brown")]


def test_southdowns_ref_rows_truma_column_only():
    w = [(57, 70, 134, "Ref"), (71, 100, 134, "TRUMA"), (113, 160, 134, "DeSCRIPTION"), (369, 390, 134, "GROVe"),
         (57, 65, 141, "02"), (71, 110, 141, "11111-42700"), (113, 140, 141, "MICA"), (145, 170, 141, "WINDOW"),
         (369, 390, 141, "842700"),
         (57, 65, 150, "03"), (71, 110, 150, "11111-02800"), (113, 140, 150, "FITTING"),
         (113, 140, 158, "WRAPPED")]          # wrapped description -> the row above is held
    rows, held = sd.ref_rows(w)
    assert rows == [("11111-42700", "MICA WINDOW")]
    assert held and held[0]["number"] == "11111-02800"
    # a table whose number column is headed "Part No" (no maker named) is not read
    w2 = [(57, 70, 97, "REF"), (71, 90, 97, "Part"), (92, 100, 97, "No"), (113, 160, 97, "DESCRIPTION"),
          (252, 280, 97, "GROVE"), (71, 110, 105, "11111-42700"), (113, 140, 105, "MICA")]
    assert sd.ref_rows(w2) == ([], [])


def test_price_list_rows_relative_columns():
    # (x0, x1, bottom, text); even page margin x ~ 20, odd page margin x ~ 51
    w = [(20, 50, 100, "11111-01"), (95, 120, 100, "196.67"), (154, 180, 100, "Heater"), (185, 200, 100, "X,"),
         (205, 230, 100, "30 mbar"), (95, 120, 109, "231.09"), (154, 200, 109, "continuation"),
         (51, 80, 200, "22222-00100"), (132, 150, 200, "39.89"), (185, 210, 200, "Front"), (215, 240, 200, "case"),
         (500, 540, 200, "Sidebar")]   # beyond number x + 400: not part of the description
    assert pl.rows_of(w) == [("11111-01", "Heater X, 30 mbar"), ("22222-00100", "Front case")]
