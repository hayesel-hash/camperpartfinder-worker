"""Synthetic-page tests for scripts/aftermarket_pdf/eberspaecher_na_accessory_tables.py pass A (29 Nov 2026 fixes).

1. A tick glyph of the last compatibility column ("~") printed on the number's line must not hide the number.
2. A variant line whose text is followed by spaces / tabs (span box longer than the glyphs) must still count as the
   right-aligned variant that ends at the first compatibility column.
"""
import importlib.util
import os
import tempfile

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "eber", os.path.join(HERE, "..", "scripts", "aftermarket_pdf", "eberspaecher_na_accessory_tables.py"))
eber = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eber)


def make_pdf(path):
    doc = pymupdf.open()
    p = doc.new_page(width=595, height=842)
    p.insert_text((506, 216), "Part number", fontsize=8.5)
    p.insert_text((400, 255), "Airtronic", fontsize=7, rotate=90)  # compatibility column label (rotated)
    p.draw_line((20, 300), (580, 300), width=0.5)  # block rules
    p.draw_line((20, 420), (580, 420), width=0.5)
    p.insert_text((30, 320), "Plastic T Piece", fontsize=8.5)
    # variant ending just left of the compatibility column, followed by spaces in the same span
    w = pymupdf.get_text_length("d = 60 mm", fontsize=8.5)
    p.insert_text((390 - w, 380), "d = 60 mm          ", fontsize=8.5)
    # tick glyph of the last compatibility column (another font) on the number's line, then the number
    tw = pymupdf.TextWriter(p.rect)
    tw.append((494, 380), "~\t ", font=pymupdf.Font("cour"), fontsize=8.5)
    tw.append((507, 380), "25.1688.89.0002", font=pymupdf.Font("helv"), fontsize=8.5)
    tw.write_text(p)
    doc.save(path)


def test_pass_a_reads_number_after_tick_and_padded_variant():
    with tempfile.TemporaryDirectory() as d:
        pdf = os.path.join(d, "t.pdf")
        make_pdf(pdf)
        out = eber.pass_a(pdf, 1, 1)
        rows = [r for _, rs, _ in out for r in rs]
        assert [(r["number"], r["description"]) for r in rows] == [("25.1688.89.0002", "Plastic T Piece, d = 60 mm")]


if __name__ == "__main__":
    test_pass_a_reads_number_after_tick_and_padded_variant()
    print("ok")
