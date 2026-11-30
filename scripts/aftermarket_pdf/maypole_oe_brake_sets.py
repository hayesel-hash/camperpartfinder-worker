"""Maypole catalogue Issue 2 (2018), pdf p32 "Original Equipment Brake Shoe Axle Sets":
Brand | Size (mm) | OE Reference | Applications | Contents per set | Code. The OE Reference is the brand's own number
(KNOTT 520066.004 ..., ALKO 1213888 ...) -> second-maker rows (supplied_document_maker_rows_v1) of the Maypole
document, publisher = the printed brand (ALKO -> AL-KO). Maypole's boxed-set codes (MP179xB) are not loaded or linked:
same OE shoes in a Maypole box, not a cross-maker replacement.

Pass A: pymupdf text lines ("KNOTT   200x50mm    520066.004 ..."). Pass B: pdfplumber words grouped by baseline.
Rows are kept only when both passes give the same brand, size and number.

usage: python3 -I maypole_oe_brake_sets.py <pdf> [page=32]   -> JSON on stdout
"""
from __future__ import annotations

import json
import re
import sys

import pdfplumber
import pymupdf

LINE = re.compile(r"^\s*(KNOTT|ALKO)\s+(\d+x\d+mm)\s+([0-9][0-9.]*)\s")
PUBLISHER = {"KNOTT": "Knott", "ALKO": "AL-KO"}


def pass_a(page) -> dict:
    out = {}
    for line in page.get_text().splitlines():
        m = LINE.match(line)
        if m:
            out[m.group(3)] = (m.group(1), m.group(2))
    return out


def pass_b(ppage) -> dict:
    rows = {}
    for w in ppage.extract_words():
        rows.setdefault(round(w["top"] / 3), []).append(w)
    out = {}
    for key in sorted(rows):
        t = [w["text"] for w in sorted(rows[key], key=lambda w: w["x0"])]
        if len(t) >= 3 and t[0] in PUBLISHER and re.fullmatch(r"\d+x\d+mm", t[1]) and re.fullmatch(r"[0-9][0-9.]*", t[2]):
            out[t[2]] = (t[0], t[1])
    return out


def read(path: str, page_no: int = 32) -> dict:
    a = pass_a(pymupdf.open(path)[page_no - 1])
    b = pass_b(pdfplumber.open(path).pages[page_no - 1])
    rows = [{"page": page_no, "number": n, "publisher": PUBLISHER[a[n][0]], "brand_printed": a[n][0],
             "description": f"Brake shoe axle set {a[n][1]} (OE reference printed by Maypole under brand {a[n][0]}; "
                            f"Maypole 'Original Equipment Brake Shoe Axle Sets')"}
            for n in sorted(a) if a.get(n) == b.get(n)]
    return {"rows": rows, "disagree": sorted(set(a) ^ set(b) | {n for n in a if n in b and a[n] != b[n]})}


if __name__ == "__main__":
    print(json.dumps(read(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 32), indent=1))
