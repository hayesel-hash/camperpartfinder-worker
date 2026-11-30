"""Timken Commercial Vehicle Bearing Catalogue E0374 (Europe, 2016) "CROSS-REFERENCE GUIDE" (pdf pp 167-214).

Each page has three columns of maker sections.  A section starts with the maker name in 12 pt bold
(" IFOR WILLIAMS "); a section that runs on into the next column or page repeats the name with "..."
("ISUZU... ").  Rows are two cells with no column header: the Timken number (left-aligned) and the
vehicle / axle maker's OE number (right-aligned in the column), e.g. "SET49 | P00002" under IFOR WILLIAMS.

Pass A: pymupdf plain text lines in reading order (a Timken cell ends with a space, the OE cell follows).
Pass B: pdfplumber words grouped per page column and baseline (first word at the column's left edge is the
Timken cell, the rest of the baseline is the OE cell; bold 12 pt words are section names).
Only rows on which both passes agree (page, section, Timken cell, OE cell) are returned as agreed.

Rows are flagged, never split:
  - `pair_both_sides`: cone / cup pairs on both sides ("18590/18520" -> "P0001/P0002"): which Timken
    number goes with which OE number is not printed (the order can differ: IW P0001 is the cup).
  - `multi_oe`: an OE cell with several numbers ("10871003 / 10871004").
  - `shared_oe`: one OE number listed against several Timken numbers on the same page / section (e.g.
    EK80002 -> SET4 and SET6 = the two bearings of a hub), so no row of it is one-for-one.

usage: python3 -I timken_cv_crossref.py <pdf> <out.json> [first_pdf_page=167] [last_pdf_page=214]
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter

import pdfplumber
import pymupdf

HEADER = re.compile(r"^(CROSS-REFERENCE GUIDE|\d+ - COMMERCIAL VEHICLE BEARINGS|COMMERCIAL VEHICLE BEARINGS - \d+)$")
COL_EDGES = (205.0, 385.0)  # page columns start at x = 36, 214, 393


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def pass_a(page, pno: int) -> list[tuple]:
    rows = []
    section = None
    lines = [l for l in page.get_text("text").split("\n") if l.strip()]
    i = 0
    while i < len(lines):
        raw = lines[i]
        s = raw.strip()
        if HEADER.match(s):
            i += 1
            continue
        if s.endswith("..."):
            section = norm(s[:-3])
            i += 1
            continue
        # a section name has no digit (every Timken / OE cell has one); the first name on a page has no
        # leading space in the text layer
        if (raw.startswith(" ") and raw.endswith(" ")) or not re.search(r"\d", s):
            section = norm(s)
            i += 1
            continue
        if raw.endswith(" ") and i + 1 < len(lines) and not lines[i + 1].endswith(" "):
            rows.append((pno, section, norm(s), norm(lines[i + 1])))
            i += 2
            continue
        rows.append((pno, section, "?", norm(s)))
        i += 1
    return rows


def pass_b(ppage, pno: int) -> list[tuple]:
    words = ppage.extract_words(extra_attrs=["fontname", "size"])
    cols: list[dict[float, list]] = [{}, {}, {}]
    for w in words:
        if w["top"] < 50 or w["top"] > 800:
            continue
        c = 0 if w["x0"] < COL_EDGES[0] else (1 if w["x0"] < COL_EDGES[1] else 2)
        cols[c].setdefault(round(w["top"], 1), []).append(w)
    rows = []
    section = None
    for c in range(3):
        for top in sorted(cols[c]):
            ws = sorted(cols[c][top], key=lambda w: w["x0"])
            if all("Bold" in w["fontname"] and w["size"] > 10 for w in ws):
                name = norm(" ".join(w["text"] for w in ws))
                section = name[:-3].strip() if name.endswith("...") else name
                continue
            left = min(w["x0"] for w in ws)
            col_left = (36.0, 214.0, 393.0)[c]
            if abs(left - col_left) > 3 or len(ws) < 2:
                rows.append((pno, section, "?", norm(" ".join(w["text"] for w in ws))))
                continue
            rows.append((pno, section, ws[0]["text"], norm(" ".join(w["text"] for w in ws[1:]))))
    return rows


def main(pdf: str, out: str, first: int = 167, last: int = 214) -> None:
    doc = pymupdf.open(pdf)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        raise SystemExit("copy-protected PDF: not read")
    a, b = [], []
    with pdfplumber.open(pdf) as pl:
        for pno in range(first, last + 1):
            a += pass_a(doc[pno - 1], pno)
            b += pass_b(pl.pages[pno - 1], pno)
    ca, cb = Counter(a), Counter(b)
    key = lambda r: (r[0], r[1] or "", r[2], r[3])
    agreed = sorted((ca & cb).elements(), key=key)
    only_a = sorted((ca - cb).elements(), key=key)
    only_b = sorted((cb - ca).elements(), key=key)
    shared = Counter((r[0], r[1], r[3]) for r in agreed)
    rows = []
    for pno, section, timken, oe in agreed:
        flags = []
        if "/" in timken and "/" in oe:
            flags.append("pair_both_sides")
        elif " / " in oe or ", " in oe:  # BPW / MAN print single numbers with commas (02,6401,20,00)
            flags.append("multi_oe")
        if shared[(pno, section, oe)] > 1:
            flags.append("shared_oe")
        if timken == "?":
            flags.append("no_timken_cell")
        rows.append({"pdf_page": pno, "section": section, "timken": timken, "oe": oe, "flags": flags})
    res = {"rows": rows, "only_pass_a": only_a, "only_pass_b": only_b,
           "sections": sorted({r[1] for r in agreed if r[1]})}
    with open(out, "w") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print(f"agreed {len(rows)}  only A {len(only_a)}  only B {len(only_b)}  sections {len(res['sections'])}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(int(x) for x in sys.argv[3:5]))
