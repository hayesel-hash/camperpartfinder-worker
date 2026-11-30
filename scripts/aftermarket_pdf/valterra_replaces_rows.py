"""Two-pass reader for "Replaces <Brand> #<number>" statements inside the product-table rows of Valterra's RV
aftermarket catalogues (the undated "RV Plumbing" compilation supplied 30 Nov 2026, printed pp 94-97 "PHOENIX -
CARTRIDGES & VALVES / PARTS"): each table row is "<Valterra number> | <description, wrapped> | <Ctn. Qty.>", the
number in red at the table's left edge and the statement inside the description ("Compression Valve, ..., Replaces
Streamway #960-0, Knobs-Hot/Cold, Pair, Brass, Carded").

A row runs from its number's baseline to the next number's baseline (or the table rule gap). Only rows whose
description holds "Replaces <Capitalised brand> #<number>" are returned; brands are taken as printed. Pass A uses
pymupdf words, pass B pdfplumber words; a row is kept only when both passes give the same Valterra number, brand,
replaced number and description. The card pages of the wholesale plumbing catalogue (statement above a
"Brand | Valterra Part No. | Old Phoenix Part No." table) are a different layout and are not read here.

usage: python3 -I valterra_replaces_rows.py <pdf> <out.json> [page ...]   (1-based pdf pages; default all)
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

PN = re.compile(r"^PF\d{5,6}[A-Z]{0,3}$|^[A-Z]{1,3}\d{2,5}[A-Z0-9-]*$")
QTY = re.compile(r"^\d{1,4}$")
STMT = re.compile(r"Replaces ([A-Z][A-Za-z]+) #([0-9A-Z][0-9A-Z-]*[0-9A-Z])")


def lines_of(words, tol=1.6):
    out = []
    for w in sorted(words, key=lambda w: (w[3], w[0])):
        if out and abs(out[-1][0][3] - w[3]) <= tol:
            out[-1].append(w)
        else:
            out.append([w])
    return [sorted(l, key=lambda w: w[0]) for l in out]


def rows(words):
    """words: (x0, x1, top, bottom, text). Returns [(number, description)]."""
    ls = lines_of(words)
    starts = []  # (line index, number word, quantity word)
    for i, l in enumerate(ls):
        # a row line: a part number followed by description words and, at least 200 pt to the right, the carton
        # quantity; photo labels (part numbers under the pictures) can share the baseline on either side
        for k, w in enumerate(l[:-2]):
            if not PN.match(w[4]) or PN.match(l[k + 1][4]):
                continue
            q = [v for v in l[k + 1:] if QTY.match(v[4]) and v[0] > w[0] + 200]
            if q:
                starts.append((i, w, q[0]))
            break
    out = []
    for k, (i, num, qty) in enumerate(starts):
        end = starts[k + 1][0] if k + 1 < len(starts) else len(ls)
        desc = [w for w in ls[i] if num[1] < w[0] and w[1] <= qty[0] - 2]
        if not desc:
            continue
        dx, qx = desc[0][0], qty[0]
        text = [w[4] for w in desc]
        prev = ls[i][0][3]
        for j in range(i + 1, end):
            nx = [w for w in ls[j] if dx - 3 <= w[0] and w[1] <= qx - 2]
            if not nx and ls[j][0][3] - prev <= 14:
                continue  # photo labels right of the table on their own baseline between two description lines
            if not nx or abs(nx[0][0] - dx) > 3 or nx[0][3] - prev > 14:
                break
            text += [w[4] for w in nx]
            prev = nx[0][3]
        out.append((num[4], " ".join(text)))
    return out


def statements(rs):
    res = []
    for num, desc in rs:
        for m in STMT.finditer(desc):
            res.append((num, m.group(1), m.group(2), desc))
    return res


def main(pdf, outp, *pages):
    raw = open(pdf, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    d = pymupdf.open(pdf)
    pl = pdfplumber.open(pdf)
    want = [int(p) for p in pages] or range(1, d.page_count + 1)
    keep, diffs = [], []
    for pg in want:
        a = statements(rows([(w[0], w[2], w[1], w[3], w[4]) for w in d[pg - 1].get_text("words")]))
        ws = pl.pages[pg - 1].dedupe_chars().extract_words()
        b = statements(rows([(w["x0"], w["x1"], w["top"], w["bottom"], w["text"]) for w in ws]))
        norm = lambda s: tuple(x.replace(" ", "") for x in s)
        sb = {norm(x) for x in b}
        sa = {norm(x) for x in a}
        for x in a:
            if norm(x) in sb:
                keep.append({"page": pg, "number": x[0], "brand": x[1], "replaced": x[2], "description": x[3]})
            else:
                diffs.append({"page": pg, "only_a": x})
        diffs += [{"page": pg, "only_b": x} for x in b if norm(x) not in sa]
    json.dump({"doc": sha, "rows": keep, "diffs": diffs}, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"sha16": sha[:16], "rows": len(keep), "diffs": len(diffs)}))


if __name__ == "__main__":
    main(*sys.argv[1:])
