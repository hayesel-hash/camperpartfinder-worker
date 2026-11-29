"""Timken "SET INTERCHANGE" table (Bearing and Seal Application Catalog 7564, BSAC 2010, printed p639).

Two side-by-side tables "Interchange Data": Timken | SKF | Federal Mogul | Cone / Cup.  Each row is a Timken
bearing set number with the SKF and Federal Mogul set numbers Timken lists against it, and the Timken cone / cup
pair (or a note such as "Components - Not sold separately", "... with locking collar", "When depleted use B39").
"NA" cells mean no interchange number; such brand cells give no row.  The MileMate table below it (Timken set ->
Timken cone / cup only, no other maker) is not read.

Pass A: pymupdf text lines in reading order (SETn, SKF, FM, cone/cup as four consecutive lines).
Pass B: pymupdf word boxes, columns from the header words of each table ("Timken", "SKF", "Federal", "Cone"),
words joined per baseline.  Rows must agree in all four cells.

usage: python3 -I timken_set_interchange.py <pdf> [pdf_page=672]
"""
from __future__ import annotations

import json
import re
import sys

import pymupdf

SET = re.compile(r"^SET\d+[A-Z]*$")


def pass_a(page) -> list[tuple[str, str, str, str]]:
    lines = [l.strip() for l in page.get_text("text").splitlines() if l.strip()]
    rows = []
    for i, l in enumerate(lines):
        if SET.match(l) and i + 3 < len(lines):
            skf, fm, cc = lines[i + 1], lines[i + 2], lines[i + 3]
            # MileMate table rows are "SETnnn" followed by a "cone / cup" cell, never by an SKF-style cell
            if "/" in skf or SET.match(skf):
                continue
            rows.append((l, skf, fm, cc))
    return rows


def pass_b(page) -> list[tuple[str, str, str, str]]:
    words = page.get_text("words")
    # header rows: "Timken" directly followed by "SKF" on the same baseline
    heads = []
    for i, w in enumerate(words[:-1]):
        n = words[i + 1]
        if w[4] == "Timken" and n[4] == "SKF" and abs(w[1] - n[1]) < 1:
            fed = next(x for x in words if x[4] == "Federal" and abs(x[1] - w[1]) < 6 and x[0] > n[0])
            cone = next(x for x in words if x[4] == "Cone" and abs(x[1] - w[1]) < 1 and x[0] > fed[0])
            heads.append((w[0], n[0], fed[0], cone[0], w[3]))
    # the MileMate header ("Timken Set Number") ends the interchange tables
    stop = min((w[1] for i, w in enumerate(words[:-2])
                if w[4] == "Timken" and words[i + 1][4] == "Set" and words[i + 2][4] == "Number"), default=1e9)
    heads.sort()
    rows = []
    for k, (x_t, x_s, x_f, x_c, y_h) in enumerate(heads):
        x_end = heads[k + 1][0] - 5 if k + 1 < len(heads) else page.rect.width
        lines: dict[float, list] = {}
        for w in words:
            if x_t - 2 <= w[0] < x_end and y_h + 2 < w[1] < stop - 2:
                key = round(w[3], 0)
                lines.setdefault(key, []).append(w)
        for y in sorted(lines):
            ws = sorted(lines[y], key=lambda w: w[0])
            cell = lambda a, b: " ".join(w[4] for w in ws if a - 2 <= w[0] < b - 2)
            t, s, f, c = cell(x_t, x_s), cell(x_s, x_f), cell(x_f, x_c), cell(x_c, x_end)
            if SET.match(t):
                rows.append((t, s, f, c))
    return rows


def read(path: str, pdf_page: int = 672) -> dict:
    doc = pymupdf.open(path)
    page = doc[pdf_page - 1]
    a, b = pass_a(page), pass_b(page)
    sa, sb = set(a), set(b)
    agreed = [r for r in a if r in sb]
    return {"pdf_page": pdf_page, "pass_a": len(a), "pass_b": len(b), "agreed": agreed,
            "only_a": sorted(sa - sb), "only_b": sorted(sb - sa)}


def claims(agreed: list[tuple[str, str, str, str]]) -> list[dict]:
    """One row per (Timken set, other maker's set number); 'NA' cells give none."""
    out = []
    for t, skf, fm, cc in agreed:
        for brand, printed, num in (("SKF", "SKF (column heading)", skf), ("Federal-Mogul", "Federal Mogul (column heading)", fm)):
            if num.upper() == "NA" or not num:
                continue
            out.append({"timken_set": t, "oem_brand": brand, "oem_brand_printed": printed, "oem_number": num,
                        "cone_cup": cc})
    return out


if __name__ == "__main__":
    r = read(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 672)
    print(json.dumps({k: v for k, v in r.items() if k != "agreed"}, indent=1))
    for row in r["agreed"]:
        print(" | ".join(row))
