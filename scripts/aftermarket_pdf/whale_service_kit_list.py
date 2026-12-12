"""Whale "Service Kits and Accessories" code lists (UK caravan catalogue 2015, PDF pp 49-50).

Layout: one or more columns per page; each entry starts with a Whale code (AK1318, DX6510BR ...) as the
first word of a line at the column's left edge, the title follows on the same line, and indented
continuation lines ("Replacement Pump Head", "(for Smartflo or Watermaster On Board)") may follow until
the next line that starts at the column edge ("Contains", the next code, or a section heading).
"Contains" component lists are not part of the title; only the first Contains line is read, and only
used to tell apart codes printed with one identical title.

Two independent passes: A = pymupdf words, B = pdfplumber words. Rows are kept only when both passes
give the same (page, code, title, first Contains line). A code printed twice with different titles (RT9000 on p50) is held.

Usage: python -I whale_service_kit_list.py <pdf> <page> [<page> ...]   (1-based PDF pages)
"""
import json
import re
import sys

CODE = re.compile(r"[A-Z]{2}\d{4}(?:[A-Z]{1,2})?")
LINE_TOL = 3.0       # same baseline
COL_WIDTH = 195.0    # a title never runs further right than this from its code
INDENT_MIN = 20.0    # continuation lines are indented past the code
MAX_GAP = 15.0       # a larger vertical gap ends the entry


def _lines(words):
    """words: (x0, top, text) -> list of lines [(top, [(x0, text), ...])] sorted top-down."""
    lines = []
    for x0, top, text in sorted(words, key=lambda w: (round(w[1]), w[0])):
        for ln in lines:
            if abs(ln[0] - top) <= LINE_TOL:
                ln[1].append((x0, text))
                break
        else:
            lines.append([top, [(x0, text)]])
    for ln in lines:
        ln[1].sort()
    lines.sort(key=lambda ln: ln[0])
    return lines


def entries_from_words(words):
    """Return list of (code, title) in reading order for one page."""
    lines = _lines(words)
    # column edges: x of codes that start a line segment (no word within 60 pt to their left on the line)
    starts = []
    for top, ws in lines:
        for i, (x0, t) in enumerate(ws):
            if CODE.fullmatch(t) and not any(0 < x0 - x < 60 for x, _ in ws[:i]):
                starts.append((x0, top, t))
    out = []
    for cx, ctop, code in starts:
        def seg(ws):
            return [t for x, t in ws if cx - 1 <= x < cx + COL_WIDTH]
        title = []
        contains = ""
        last = ctop
        for top, ws in lines:
            if abs(top - ctop) <= LINE_TOL:
                title += [t for x, t in ws if cx + 1 < x < cx + COL_WIDTH]
            elif top > ctop:
                in_col = [(x, t) for x, t in ws if cx - 1 <= x < cx + COL_WIDTH]
                if not in_col:
                    continue
                if top - last > MAX_GAP or in_col[0][0] < cx + INDENT_MIN:
                    if in_col[0][1] == "Contains" and top - last <= MAX_GAP:
                        contains = " ".join(t for _, t in in_col[1:])
                    break
                title += seg(ws)
                last = top
        out.append((code, " ".join(title).strip(), contains))
    return out


def pass_a(path, pages):
    import pymupdf
    doc = pymupdf.open(path)
    rows = []
    for p in pages:
        words = [(w[0], w[1], w[4]) for w in doc[p - 1].get_text("words")]
        rows += [(p, c, t, k) for c, t, k in entries_from_words(words)]
    return rows


def pass_b(path, pages):
    import pdfplumber
    rows = []
    with pdfplumber.open(path) as pdf:
        for p in pages:
            words = [(w["x0"], w["top"], w["text"]) for w in pdf.pages[p - 1].extract_words(keep_blank_chars=False)]
            rows += [(p, c, t, k) for c, t, k in entries_from_words(words)]
    return rows


def compare(a, b):
    agreed = [r for r in a if r in b]
    disagree = [r for r in a if r not in b] + [r for r in b if r not in a]
    titles = {}
    for p, c, t, _ in agreed:
        titles.setdefault(c, set()).add(t)
    held = sorted(c for c, ts in titles.items() if len(ts) > 1)
    seen, keep = set(), []
    for r in agreed:
        if r[1] in held or r[1] in seen:
            continue
        seen.add(r[1])
        keep.append(r)
    # several codes printed with one identical title (EM9402 / 9403 / 9406 / 9407 "Watermaster Mains
    # Connection"): the first "Contains" line, read by both passes, tells them apart
    same = {}
    for r in keep:
        same.setdefault(r[2], []).append(r)
    named = []
    for p, c, t, k in keep:
        name = f"{t} - {k}" if len(same[t]) > 1 and k else t
        named.append((p, c, name))
    return named, held, disagree


if __name__ == "__main__":
    path, pages = sys.argv[1], [int(x) for x in sys.argv[2:]]
    a, b = pass_a(path, pages), pass_b(path, pages)
    keep, held, disagree = compare(a, b)
    print(json.dumps({"pass_a": len(a), "pass_b": len(b), "agreed_unique": len(keep), "held_codes": held,
                      "disagree": disagree, "rows": keep}, indent=1))
