"""Dexter "Seal Replacement & Cross Reference Chart" (one page, InDesign 2018, www.dexteraxle.com):
ruled table  Dexter | Service Kit No. | National | NOK | Chicago Rawhide.  "–" = no number; a grey cell
"NO CROSS REFERENCE" spans the three seal-maker columns.

One row per (Dexter seal, seal-maker number): Dexter states its seal cross-references to that maker's seal.
The Service Kit No. is kept as a qualifier (a Dexter kit, not another maker's part).

Pass A: word boxes, columns from the header words' x ranges, rows by baseline.
Pass B: text-line order: after the header, cells come five per row ("NO CROSS REFERENCE" counts as three cells).
Only rows both passes give identically are returned.  A Dexter number that does not follow the chart's own
NNN-NNN-NN pattern starting "010-" is returned with a hold reason (never corrected).
usage: python3 -I dexter_seal_xref.py <pdf>   -> JSON {rows, holds}
"""
from __future__ import annotations

import json
import re
import sys

MAKERS = ["National", "NOK", "Chicago Rawhide"]
NOXREF = "NO CROSS REFERENCE"


def header_columns(words):
    """x-centre of each column from the header words (y of the 'Dexter' header)."""
    hdr = next(w for w in words if w[4] == "Dexter" and w[1] < 150)
    line = sorted([w for w in words if abs(w[1] - hdr[1]) < 2], key=lambda w: w[0])
    labels = {"Dexter": ["Dexter"], "Kit": ["Service", "Kit", "No."], "National": ["National"], "NOK": ["NOK"],
              "Chicago Rawhide": ["Chicago", "Rawhide"]}
    cols = {}
    for k, toks in labels.items():
        ws = [w for w in line if w[4] in toks]
        cols[k] = (min(w[0] for w in ws) + max(w[2] for w in ws)) / 2
    return cols, hdr[3]


def pass_a(words):
    cols, y0 = header_columns(words)
    body = [w for w in words if w[1] > y0 + 2 and not w[4].startswith("www.")]
    rows = {}
    for w in body:
        rows.setdefault(round(w[3]), []).append(w)
    out = []
    for y in sorted(rows):
        ws = sorted(rows[y], key=lambda w: w[0])
        text = " ".join(w[4] for w in ws)
        if NOXREF in text:
            first = [w for w in ws if w[4] not in NOXREF.split()]
            cells = {k: None for k in cols}
            for w in first:
                k = min(cols, key=lambda c: abs(cols[c] - (w[0] + w[2]) / 2))
                cells[k] = w[4]
            cells.update({m: NOXREF for m in MAKERS})
        else:
            cells = {k: None for k in cols}
            for w in ws:
                k = min(cols, key=lambda c: abs(cols[c] - (w[0] + w[2]) / 2))
                cells[k] = w[4] if cells[k] is None else cells[k] + " " + w[4]
        if cells.get("Dexter"):
            out.append(cells)
    return out


def pass_b(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    k = lines.index("Chicago Rawhide") + 1
    toks = []
    for l in lines[k:]:
        if l.startswith("www."):
            break
        toks += [NOXREF] * 3 if l == NOXREF else [l]
    out = []
    for i in range(0, len(toks) - 4, 5):
        d, kit, *m = toks[i:i + 5]
        out.append({"Dexter": d, "Kit": kit, "National": m[0], "NOK": m[1], "Chicago Rawhide": m[2]})
    return out


def rows_from(cells_list):
    rows, holds = [], []
    for c in cells_list:
        dex, kit = c["Dexter"], c["Kit"]
        for m in MAKERS:
            v = c[m]
            if v in (None, "–", NOXREF):
                continue
            r = {"dexter": dex, "kit": None if kit in (None, "–") else kit, "maker": m, "number": v}
            if not re.fullmatch(r"010-\d{3}-\d{2}", dex):
                holds.append({**r, "why": f"Dexter number printed {dex} does not follow the chart's 010-NNN-NN pattern; not corrected"})
            else:
                rows.append(r)
    return rows, holds


def main(path):
    import pymupdf
    doc = pymupdf.open(path)
    if not doc.permissions & pymupdf.PDF_PERM_COPY:
        print(json.dumps({"rows": [], "holds": ["copy-protected, not read"]}))
        return
    p = doc[0]
    a, b = pass_a(p.get_text("words")), pass_b(p.get_text())
    ra, ha = rows_from(a)
    rb, hb = rows_from(b)
    agreed = [r for r in ra if r in rb]
    print(json.dumps({"rows": agreed, "holds": [h for h in ha if h in hb],
                      "only_a": [r for r in ra if r not in rb], "only_b": [r for r in rb if r not in ra],
                      "no_cross_reference": [c["Dexter"] for c in a if c["National"] == NOXREF]}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
