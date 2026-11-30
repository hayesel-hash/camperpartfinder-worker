"""Thetford European spare parts lists: the "Optional Extra's (not shown on picture)" page (e.g. AQUA MAGIC Bravura
0426, p3), which has no "Spare part number" header, so thetford_eu_spare_list.py does not read it.

Layout: letter (A, B, ...) | description, optionally followed by an italic production-date line ("< 30 March 2001",
"≥ 30 March 2001") | one or more numbers, each optionally over an italic size line ("203mm") | picture.
Grey numbers (fill colour not black) are "not available anymore" per the list's printed legend
("Xxxxxxx = not available anymore", p2) - the row keeps that note; no supersession is inferred between a grey number
and a black number in the same row.

Pass A: pymupdf spans (colour from the span). Pass B: pdfplumber words (colour from the characters'
non_stroking_color). Row band = from a letter's baseline to the next letter's. Rows are kept only when both passes
give the same number, description and note.

usage: python3 -I thetford_optional_extras.py <pdf> <page>   -> JSON on stdout
"""
from __future__ import annotations

import json
import re
import sys

import pdfplumber
import pymupdf

LETTER = re.compile(r"^[A-Z]$")
NUM = re.compile(r"^\d{5,7}$")
SIZE = re.compile(r"^\d+\s?mm$")
DATE = re.compile(r"^[<>≤≥]\s?\d{1,2} \w+ \d{4}$")
NUM_X = 280          # numbers sit right of this (pt); descriptions between the letter and this


def build(items, letter_x_max=80):
    """items: (x0, top, text, grey). Returns {number: (description, note)}."""
    letters = sorted((t, x, s) for x, t, s, g in items if x < letter_x_max and LETTER.match(s))
    out = {}
    for k, (top, _, letter) in enumerate(letters):
        lo = top - 8
        hi = letters[k + 1][0] - 8 if k + 1 < len(letters) else top + 40
        band = sorted((t, x, s, g) for x, t, s, g in items if lo <= t < hi and x >= letter_x_max)
        desc = [s for t, x, s, g in band if x < NUM_X and not DATE.match(s)]
        date = [s for t, x, s, g in band if x < NUM_X and DATE.match(s)]
        nums = sorted((x, t, s, g) for t, x, s, g in band if x >= NUM_X and NUM.match(s))
        sizes = [(x, t, s) for t, x, s, g in band if x >= NUM_X and SIZE.match(s)]
        for x, t, s, g in nums:
            size = [z for zx, zt, z in sizes if abs(zx - x) < 12 and 0 < zt - t < 20]
            d = " ".join(desc)
            if size:
                d += f" {size[0].replace(' ', '')}"
            if date:
                d += f" (production date {' '.join(date)})"
            note = "not available anymore" if g else ""
            out[s] = (d, note, letter)
    return out


def pass_a(page):
    items = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            text = " ".join("".join(s["text"] for s in l["spans"]).split())
            if not text:
                continue
            grey = any(s["color"] != 0 for s in l["spans"] if s["text"].strip())
            items.append((round(l["bbox"][0], 1), round(l["bbox"][1], 1), text, grey))
    return items


def pass_b(ppage):
    words = ppage.extract_words(extra_attrs=["non_stroking_color"])
    rows = {}
    for w in words:
        rows.setdefault((round(w["top"] / 2), w["x0"] >= NUM_X), []).append(w)
    items = []
    for key in sorted(rows):
        ws = sorted(rows[key], key=lambda w: w["x0"])
        seg = [ws[0]]
        for w in ws[1:] + [None]:
            if w is not None and w["x0"] - seg[-1]["x1"] < 8:
                seg.append(w)
                continue
            col = seg[0]["non_stroking_color"]
            grey = col not in (None, (0,), [0], (0, 0, 0), [0, 0, 0], (0, 0, 0, 1), [0, 0, 0, 1], 0)
            items.append((round(seg[0]["x0"], 1), round(seg[0]["top"], 1), " ".join(s["text"] for s in seg), grey))
            if w is not None:
                seg = [w]
    return items


def read(path: str, page_no: int) -> dict:
    doc = pymupdf.open(path)
    pl = pdfplumber.open(path)
    a = build(pass_a(doc[page_no - 1]))
    b = build(pass_b(pl.pages[page_no - 1]))
    rows, disagree = [], []
    for n in sorted(set(a) | set(b), key=lambda n: (a.get(n) or b.get(n))[2]):
        if a.get(n) != b.get(n):
            disagree.append({"number": n, "a": a.get(n), "b": b.get(n)})
            continue
        d, note, letter = a[n]
        rows.append({"page": page_no, "number": n, "letter": letter,
                     "description": d + (f" ({note})" if note else "")})
    tokens = set(re.findall(r"\b\d{5,7}\b", doc[page_no - 1].get_text()))
    return {"rows": rows, "disagree": disagree, "numbers_not_read": sorted(tokens - {r["number"] for r in rows})}


if __name__ == "__main__":
    print(json.dumps(read(sys.argv[1], int(sys.argv[2])), indent=1, ensure_ascii=False))
