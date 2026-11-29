"""National Oil Seals "COMPETITIVE INTERCHANGES" (Industrial Applications, Product Specifications & Interchange
Guide 430i, (c) 2019 Federal-Mogul Motorparts LLC), pdf pp 164-707.

Four column groups a page, each "Mfr No. | Mfr. | National": the competitor / equipment maker's number, the maker's
abbreviation (legend on pdf pp 161-163, e.g. C-R = Chicago Rawhide, DEXTE = Dexter Axle, AL-KO = AL-KO Kober) and the
National seal number in bold.  A superscript after the National number is a footnote: 28 = "Industrial Size/Type",
29 = "Minor Width Difference".  In the text layer the superscript is glued to the number ("473442" + "28" ->
"47344228"), so both passes read font sizes.

Pass A: pymupdf dict spans (size, flags, origin); superscript = span smaller than the row's number span.
Pass B: pdfplumber chars (size, x, top) grouped into runs; same cell rules.  Rows must agree in all four fields
(mfr_no, abbrev, national, footnote).

    read(path, pages, keep=lambda abbrev, mfr_no: True) -> {"agreed": [...], "only_a": [...], "only_b": [...]}

usage: python3 -I national_interchange.py <pdf> <first_pdf_page> <last_pdf_page> [ABBREV ...]
"""
from __future__ import annotations

import json
import re
import sys

import pymupdf

FOOTNOTES = {"28": "Industrial Size/Type", "29": "Minor Width Difference"}


def _columns(words) -> tuple[list[float], float]:
    hs = [w for i, w in enumerate(words[:-1]) if w[4] == "Mfr" and words[i + 1][4] == "No."]
    return sorted(w[0] for w in hs), max((w[3] for w in hs), default=0.0)


def _cells(items, cols, page_w, head_y=0.0):
    """items: (x0, baseline_y, text, size, x1). Returns rows [(mfr_no, abbrev, national, footnote)]."""
    rows = []
    bounds = cols + [page_w]
    for c0, c1 in zip(bounds, bounds[1:]):
        col = [it for it in items if c0 - 3 <= it[0] < c1 - 3 and it[1] > head_y + 1 and it[2].strip()]
        if not col:
            continue
        main = sorted((it for it in col), key=lambda it: it[1])
        # group by baseline (superscripts sit ~3 pt higher and are smaller)
        sizes = [round(it[3], 1) for it in col]
        big = max(set(sizes), key=sizes.count)
        lines: list[list] = []
        for it in sorted(col, key=lambda it: (it[1], it[0])):
            if it[3] >= big - 1.5:
                for ln in lines:
                    if abs(ln[0] - it[1]) < 1.5:
                        ln[1].append(it)
                        break
                else:
                    lines.append([it[1], [it]])
        sups = [it for it in col if it[3] < big - 1.5]
        for y, its in lines:
            its.sort(key=lambda it: it[0])
            nat = [it for it in its if it[0] >= c0 + 84]
            rest = [it for it in its if it[0] < c0 + 84]
            if len(rest) < 2 or not nat:
                continue
            # Mfr. cell is right-aligned (ends ~c0+79): the rightmost run left of the National column;
            # everything before it is the Mfr No. cell (left-aligned at c0), joined as printed
            abbrev = rest[-1][2].strip()
            parts = rest[:-1]
            mfr_no = parts[0][2]
            for prev, it in zip(parts, parts[1:]):
                mfr_no += ("" if it[0] - prev[4] < 1.0 else " ") + it[2]
            mfr_no = mfr_no.strip()
            national = "".join(it[2] for it in nat).strip()
            fn = "".join(s[2] for s in sorted(sups, key=lambda s: s[0])
                         if 0 < y - s[1] < 6 and s[0] >= c0 + 84).strip()
            if mfr_no and national and mfr_no not in ("Mfr No.",) and national != "National":
                rows.append((mfr_no, abbrev, national, fn))
    return rows


def pass_a(page) -> list[tuple]:
    words = page.get_text("words")
    cols, head_y = _columns(words)
    items = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            for sp in ln["spans"]:
                t = sp["text"].strip()
                if not t:
                    continue
                # a span can hold several cells ("A0383" alone, but "CATER" separate); split on 2+ spaces
                items.append((sp["bbox"][0], sp["origin"][1], t, sp["size"], sp["bbox"][2]))
    return _cells(items, cols, page.rect.width, head_y)


def pass_b(plpage, words_for_cols) -> list[tuple]:
    cols, head_y = _columns(words_for_cols)
    chars = [c for c in plpage.chars if not c["text"].startswith("(cid:") and not c["text"].isspace()
             and c.get("upright", True)]
    # fake-bold overprint: the same glyph drawn again at (almost) the same place -> keep the first
    kept, seen = [], {}
    for ch in chars:
        key = (ch["text"], round(ch["top"]))
        if any(abs(ch["x0"] - x) < 0.8 for x in seen.get(key, [])):
            continue
        seen.setdefault(key, []).append(ch["x0"])
        kept.append(ch)
    runs = []
    cur = None
    for ch in sorted(kept, key=lambda c: (round(c["top"]), c["x0"])):
        if (cur and abs(ch["size"] - cur["size"]) < 0.3 and abs(ch["top"] - cur["top"]) < 1.0
                and -0.5 <= ch["x0"] - cur["x1"] < 2.5):
            cur["text"] += ch["text"]
            cur["x1"] = ch["x1"]
        else:
            cur = {"x0": ch["x0"], "x1": ch["x1"], "top": ch["top"], "bottom": ch["bottom"],
                   "size": ch["size"], "text": ch["text"]}
            runs.append(cur)
    items = [(r["x0"], r["bottom"] - 0.22 * r["size"], r["text"], r["size"], r["x1"]) for r in runs]
    return _cells(items, cols, plpage.width, head_y)


def read(path: str, first: int, last: int, keep=None) -> dict:
    import pdfplumber
    keep = keep or (lambda abbrev, no: True)
    doc = pymupdf.open(path)
    a_rows, pages_needed = {}, set()
    for p in range(first, last + 1):
        for r in pass_a(doc[p - 1]):
            if keep(r[1], r[0]):
                a_rows.setdefault(p, []).append(r)
                pages_needed.add(p)
    b_rows = {}
    with pdfplumber.open(path) as pdf:
        for p in sorted(pages_needed):
            b_rows[p] = [r for r in pass_b(pdf.pages[p - 1], doc[p - 1].get_text("words")) if keep(r[1], r[0])]
    agreed, only_a, only_b = [], [], []
    for p in sorted(pages_needed):
        sa, sb = set(a_rows.get(p, [])), set(b_rows.get(p, []))
        agreed += [(p,) + r for r in a_rows[p] if r in sb]
        only_a += [(p,) + r for r in sorted(sa - sb)]
        only_b += [(p,) + r for r in sorted(sb - sa)]
    return {"agreed": agreed, "only_a": only_a, "only_b": only_b}


if __name__ == "__main__":
    path, first, last = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    wanted = set(sys.argv[4:])
    r = read(path, first, last, (lambda ab, no: ab in wanted) if wanted else None)
    print(json.dumps({"agreed": len(r["agreed"]), "only_a": r["only_a"][:20], "only_b": r["only_b"][:20]}, indent=1))
    for row in r["agreed"][:50]:
        print(row)
