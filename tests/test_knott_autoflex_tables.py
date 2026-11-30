"""Synthetic-geometry tests for scripts/aftermarket_pdf/knott_autoflex_tables.py (no maker content)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts", "aftermarket_pdf"))
import knott_autoflex_tables as K  # noqa: E402


def W(text, x0, top, w=None, h=10):
    return dict(text=text, x0=x0, x1=x0 + (w or 5.5 * len(text)), top=top, bottom=top + h)


def band(*lines):
    return [dict(words=list(l)) for l in lines]


def test_matrix_header_spanning_label_becomes_model_columns():
    b = band([W("Item", 63, 471), W("Article", 362, 471, 31), W("number", 396, 471, 37)],
             [W("Description", 146, 477, 55)],
             [W("№", 68, 483, 11), W("F160", 295, 483, 23), W("F200", 351, 483, 23), W("F200ET0", 405, 483, 41),
              W("F250", 476, 483, 23)])
    cols = K.header_columns(b)
    arts = [c for c in cols if c["art"]]
    assert [c["label"] for c in arts] == ["F160", "F200", "F200ET0", "F250"]
    assert all(c["span"] == "Article number" for c in arts)
    assert any(c["label"] == "Description" for c in cols)


def test_two_line_labels_and_single_article_column():
    b = band([W("Joint", 262, 569, 24), W("size", 288, 569, 19), W("ECE", 357, 569, 21), W("Article", 421, 569, 31)],
             [W("Type", 201, 575, 22)],
             [W("(mm)", 272, 581, 25), W("number", 349, 581, 37), W("number", 418, 581, 37)])
    cols = K.header_columns(b)
    labels = [c["label"] for c in cols]
    assert labels == ["Type", "Joint size (mm)", "ECE number", "Article number"]
    assert [c["art"] for c in cols] == [False, False, False, True]


def test_unit_row_under_letter_columns_is_split():
    b = band([W("Type", 60, 500, 22), W("A", 120, 500, 6), W("B", 150, 500, 6), W("Article", 200, 500, 31)],
             [W("(mm)", 112, 506, 22), W("(mm)", 141, 506, 22), W("number", 197, 506, 37)])
    labels = [c["label"] for c in K.header_columns(b)]
    assert "A (mm)" in labels and "B (mm)" in labels


def test_matrix_row_merges_models_and_holds_non_article_shapes():
    cols = [dict(x0=63, x1=84, label="Item №", art=False, span=None),
            dict(x0=146, x1=201, label="Description", art=False, span=None),
            dict(x0=295, x1=318, label="F160", art=True, span="Article number"),
            dict(x0=351, x1=374, label="F200", art=True, span="Article number")]
    data = [W("3", 71, 519, 5), W("O-ring", 89, 519, 28), W("6X0034.001", 265, 519, 54), W("6X0034.001", 335, 519, 54)]
    holds = []
    rows = K.read_row(data, cols, "SPARE PARTS", 5, holds)
    assert len(rows) == 1 and rows[0]["number"] == "6X0034.001"
    assert rows[0]["description"] == "SPARE PARTS; O-ring; Article number column: F160, F200"
    data2 = [W("2", 71, 507, 5), W("Dust", 89, 507, 21), W("cap", 112, 507, 16), W("6B1832C002", 263, 507, 58)]
    holds = []
    assert K.read_row(data2, cols, "SPARE PARTS", 5, holds) == []
    assert holds and holds[0]["reason"].startswith("not an article number shape")


def test_heading_ignores_small_captions_but_takes_full_size_section_titles():
    big = [dict(top=70, bottom=90, size=20, text="COUPLING HEAD FOR ISO/50"),
           dict(top=110, bottom=130, size=24, text="K 30U"),
           dict(top=470, bottom=490, size=24, text="AV 30, 35"),
           dict(top=600, bottom=620, size=20, text="X")]
    assert K.heading_for(big, 700) == "COUPLING HEAD FOR ISO/50"
    big2 = [dict(top=70, bottom=90, size=20, text="ACCESSORIES FOR COUPLING HEADS"),
            dict(top=480, bottom=500, size=20, text="LOCKS FOR COUPLING HEADS")]
    assert K.heading_for(big2, 600) == "LOCKS FOR COUPLING HEADS"
    assert K.heading_for(big2, 200) == "ACCESSORIES FOR COUPLING HEADS"
