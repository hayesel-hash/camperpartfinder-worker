"""Autodist (Automatic Distributors) 2016 trailer catalogue: tables with a MANUFACTURER column.

A few Autodist tables print ``PART # | LENGTH | MANUFACTURER | price | code`` where PART # is the named
maker's own number (Hopkins 648015, Optronics OP242, Peterson PM5400B) rather than an Autodist stock number.
This reader takes only those tables; every other Autodist table (PART # = Autodist stock, MFG # = unnamed
maker) is out of scope and never read here.

Two independent passes:
- pass A: pymupdf words (``page.get_text("words")``) and 14 pt spans for the headings;
- pass B: pdfplumber ``extract_words`` and 14 pt characters grouped into lines.
Each table is paired with the nearest 14 pt product heading above its header row in the same half of the
page, and with the nearest section band ("... CONNECTORS") above that. Rows both passes give identically are
kept; nothing is inferred (a row whose maker cell is not printed is dropped).

usage: python -I autodist_maker_column_tables.py <pdf> <page> [<page> ...]   (1-based PDF pages)
"""
from __future__ import annotations

import json
import re
import sys

NUMBER = re.compile(r"^[A-Z0-9][A-Z0-9./-]{2,}$")
PRICE = re.compile(r"^\d+\.\d\d$")
SECTION = re.compile(r"CONNECTORS$|FLAT CONNECTORS")


def _half(x0: float, mid: float) -> int:
    return 0 if x0 < mid else 1


def _lines(words, tol=2.5):
    """words: (x0, top, x1, bottom, text) -> list of lines (sorted by x), grouped by top."""
    out: list[list] = []
    for w in sorted(words, key=lambda w: (round(w[1]), w[0])):
        if out and abs(out[-1][0][1] - w[1]) <= tol:
            out[-1].append(w)
        else:
            out.append([w])
    return [sorted(l, key=lambda w: w[0]) for l in out]


def _tables(words, headings, mid):
    """Find MANUFACTURER tables. headings: list of (x0, top, bottom, text) 14 pt lines."""
    rows = []
    lines = _lines(words)
    for i, line in enumerate(lines):
        texts = [w[4] for w in line]
        if "MANUFACTURER" not in texts or "PART" not in texts:
            continue
        # a header line may hold two tables (left and right halves): split by half
        for half in (0, 1):
            hdr = [w for w in line if _half(w[0], mid) == half]
            if not any(w[4] == "MANUFACTURER" for w in hdr):
                continue
            col_part = next(w[0] for w in hdr if w[4] == "PART")
            col_len = next(w[0] for w in hdr if w[4] == "LENGTH")
            col_man = next(w[0] for w in hdr if w[4] == "MANUFACTURER")
            top = hdr[0][1]
            above = [h for h in headings if _half(h[0], mid) == half and h[2] <= top + 1]
            sect = [h for h in headings if SECTION.search(h[3]) and h[2] <= top + 1]
            prod = [h for h in above if not SECTION.search(h[3])]
            heading = ""
            if prod:
                last = max(prod, key=lambda h: h[1])
                block = [h for h in prod if last[1] - h[1] <= 16 and h[1] <= last[1]]
                heading = " ".join(h[3].strip() for h in sorted(block, key=lambda h: h[1]))
            section = max(sect, key=lambda h: h[1])[3].strip() if sect else ""
            prev = top
            for line2 in lines[i + 1:]:
                # cells of this table only: right of the PART # column (drops the side tab labels)
                cells = [w for w in line2 if _half(w[0], mid) == half and w[0] >= col_part - 5]
                if not cells:
                    continue
                if cells[0][1] - prev > 22:
                    break
                num = cells[0][4]
                if abs(cells[0][0] - col_part) > 5 or not NUMBER.match(num) or num in ("PART",):
                    break
                length = " ".join(w[4] for w in cells if col_len - 4 <= w[0] < col_man - 4)
                maker = " ".join(w[4] for w in cells if col_man - 4 <= w[0] and not PRICE.match(w[4])
                                 and w[4] != "G")
                price = next((w[4] for w in cells if PRICE.match(w[4])), "")
                prev = cells[0][1]
                if not maker or not price:
                    continue
                rows.append({"number": num, "maker": maker, "length": length, "price": price,
                             "heading": heading, "section": section})
    return rows


def pass_a(path: str, pageno: int):
    import pymupdf
    page = pymupdf.open(path)[pageno - 1]
    mid = page.rect.width / 2
    words = [(w[0], w[1], w[2], w[3], w[4]) for w in page.get_text("words")]
    heads = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if 13.5 <= s["size"] <= 14.5 and s["text"].strip():
                    heads.append((s["bbox"][0], s["bbox"][1], s["bbox"][3], s["text"]))
    return _tables(words, heads, mid)


def pass_b(path: str, pageno: int):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[pageno - 1]
        mid = float(page.width) / 2
        words = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"])
                 for w in page.extract_words(keep_blank_chars=False, use_text_flow=False)]
        chars = [c for c in page.chars if 13.5 <= c["size"] <= 14.5]
        heads = []
        for line in _lines([(c["x0"], c["top"], c["x1"], c["bottom"], c["text"]) for c in chars], tol=1.5):
            # split a line where the gap between characters is large (two headings side by side)
            run = [line[0]]
            for c in line[1:]:
                if c[0] - run[-1][2] > 30:
                    heads.append((run[0][0], run[0][1], run[0][3], "".join(x[4] for x in run)))
                    run = [c]
                else:
                    run.append(c)
            heads.append((run[0][0], run[0][1], run[0][3], "".join(x[4] for x in run)))
        return _tables(words, heads, mid)


def norm(rows):
    return [(r["number"], r["maker"], r["length"], r["price"], re.sub(r"\s+", " ", r["heading"]),
             re.sub(r"\s+", " ", r["section"])) for r in rows]


def read(path: str, pages: list[int]):
    out = []
    for p in pages:
        a, b = norm(pass_a(path, p)), norm(pass_b(path, p))
        agree = [r for r in a if r in b]
        out.append({"page": p, "pass_a": len(a), "pass_b": len(b), "agree": agree,
                    "only_a": [r for r in a if r not in b], "only_b": [r for r in b if r not in a]})
    return out


if __name__ == "__main__":
    print(json.dumps(read(sys.argv[1], [int(x) for x in sys.argv[2:]]), indent=1, ensure_ascii=False))
