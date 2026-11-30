import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "comet_article_tiles", os.path.join(HERE, "..", "scripts", "aftermarket_pdf", "comet_article_tiles.py"))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def L(x0, top, text, bold=True, size=8.0):
    return {"x0": x0, "x1": x0 + 5 * len(text), "top": top, "bottom": top + size * 1.15, "size": size, "bold": bold, "text": text}


def test_join_lines_keeps_line_end_hyphen():
    assert c.join_lines(["mit entlüftetem Rück-", "schlagventil und Filter"]) == "mit entlüftetem Rück-schlagventil und Filter"
    assert c.join_lines(["Wand- und Decken-", "Halter"]) == "Wand- und Decken- Halter"


def test_label_of_joins_each_language_column():
    cands = [L(31, 354.9, "mit entlüftetem Rück-"), L(127.6, 354.9, "with vented non-return-"),
             L(31, 364.5, "schlagventil und Filter"), L(127.6, 364.5, "valve and filter")]
    assert c.label_of(cands) == "mit entlüftetem Rück-schlagventil und Filter / with vented non-return-valve and filter"


def test_tile_title_below_bold_number():
    lines = [L(28, 64, "Zubehör", size=12), L(28, 78, "Accessories", size=12),
             L(164.4, 128.3, "3001.05.00"), L(164.4, 137.9, "Pumpengruppe / pump assembly"), L(164.4, 147.5, "Bi-COMET"),
             L(164.4, 159.4, "Bi-COMET", bold=False, size=7.0)]
    rows, skipped, held = c.read_page(lines, 14)
    assert rows == [(14, "3001.05.00", "Zubehör Accessories - Pumpengruppe / pump assembly Bi-COMET", "tile")]


def test_two_heading_blocks_are_ambiguous():
    lines = [L(28, 64, "Faserfeinfilter", size=12), L(28, 78, "mesh filter", size=12),
             L(28, 96, "Schlauchstutzen", size=12), L(28, 111, "hose connector", size=12)]
    assert c.heading(lines) is None


def test_non_bold_number_skipped():
    rows, skipped, held = c.read_page([L(100, 300, "1300.01.00", bold=False)], 24)
    assert rows == [] and skipped == 1
