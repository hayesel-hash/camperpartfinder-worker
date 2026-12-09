"""Two-pass reader for MPK rooflight spare-parts matrices (e.g. "Fitting and Operating Instructions Rooflight Model 42,
46/4600, 44/4400", Stand Jan. 2011, pdf p9): a table  No. | Spare parts | <colour columns: beige | white RAL 9001 | grey>
under "Colour frame:". An item line ("1a Replacement dome model 42") may carry the numbers itself or be followed by variant
lines without an item number ("opaque - 150 cm³ air-flow  420.52VB  420.52VW  420.52VG"). A line with neither an item
number nor numbers is a section heading ("Replacement frame, roller, net for rooflights") and closes the current item.

Description = item text [+ " - " + variant text] + " (frame colour <column>)"; when all colour cells print the same number
(420.99S, 8000.4) the row is colour-neutral. A cell must be exactly one MPK-shaped number; a cell printed in two pieces
("440.52 VB-3") is held, never joined. A number printed with two descriptions is held. Notes below the table (colour code
"AW" instead of "W" for the old white) name no number and are not turned into numbers.

Pass A: pymupdf words; pass B: pdfplumber words; rows are kept only when both passes give the same (number, description).
usage: python3 -I mpk_spare_matrix.py <pdf> <page (1-based)> <out.json> "<section label>"
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

ITEM = re.compile(r"^\d{1,2}[a-z]?$")
NUM = re.compile(r"^\d{3,4}\.\d{1,2}[A-Z]{0,3}(-\d)?$")


def lines_of(words, tol=2.5):
    out = []
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - yc) <= tol:
            out[-1][1].append(w)
        else:
            out.append([yc, [w]])
    return [(y, sorted(ws, key=lambda w: w[0])) for y, ws in out]


def read(words):
    hdr = [w for w in words if w[4] == "No."]
    beige = [w for w in words if w[4] == "beige"]
    white = [w for w in words if w[4] == "white"]
    grey = [w for w in words if w[4] == "grey"]
    if not (hdr and beige and white and grey):
        return [], [{"reason": "header not found"}]
    y0 = hdr[0][3]
    cols = [("beige", beige[0][0] - 8), ("white RAL 9001", white[0][0] - 8), ("grey", grey[0][0] - 8)]
    xnum = cols[0][1]
    rows, held = [], []
    item = None
    for yc, ws in lines_of([w for w in words if (w[1] + w[3]) / 2 > y0 + 2]):
        first = ws[0]
        has_item = first[0] < 100 and ITEM.match(first[4])
        desc_w = [w for w in ws if (not has_item or w is not first) and w[0] < xnum]
        cells = []
        for k, (name, x) in enumerate(cols):
            x1 = cols[k + 1][1] if k + 1 < len(cols) else 10 ** 6
            cells.append((name, [w[4] for w in ws if x <= w[0] < x1]))
        desc = " ".join(w[4] for w in desc_w)
        if has_item:
            item = {"no": first[4], "text": desc}
            line_desc = desc
        elif not any(c for _, c in cells):
            item = None  # section heading / footer / note
            continue
        else:
            if item is None:
                held.append({"reason": "numbers without an item", "line": " ".join(w[4] for w in ws)})
                continue
            line_desc = item["text"] + (" - " + desc if desc else "")
        if not any(c for _, c in cells):
            continue
        toks = [c for _, c in cells]
        if any(len(c) != 1 or not NUM.match(c[0]) for c in toks):
            for name, c in cells:
                if len(c) == 1 and NUM.match(c[0]) and len(set(map(tuple, toks))) > 1:
                    rows.append((item["no"], c[0], f"{line_desc} (frame colour {name})"))
                else:
                    held.append({"item": item["no"], "colour": name, "cell": c, "text": line_desc,
                                 "reason": "cell is not exactly one MPK number"})
            continue
        if len({c[0] for c in toks}) == 1:
            rows.append((item["no"], toks[0][0], line_desc))
        else:
            for name, c in cells:
                rows.append((item["no"], c[0], f"{line_desc} (frame colour {name})"))
    return rows, held


def main(pdf, page, outp, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    pno = int(page)
    doc = pymupdf.open(pdf)
    wa = [(w[0], w[1], w[2], w[3], w[4]) for w in doc[pno - 1].get_text("words")]
    with pdfplumber.open(pdf) as pl:
        wb = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pl.pages[pno - 1].extract_words(x_tolerance=1.5)]
    ra, ha = read(wa)
    rb, hb = read(wb)
    sb = set((n, d) for _, n, d in rb)
    keep = [r for r in ra if (r[1], r[2]) in sb]
    diffs = [r for r in ra if (r[1], r[2]) not in sb] + [r for r in rb if (r[1], r[2]) not in set((n, d) for _, n, d in ra)]
    seen, conflict = {}, set()
    for _, n, d in keep:
        if n in seen and seen[n] != d:
            conflict.add(n)
        seen.setdefault(n, d)
    lines, done = [], set()
    for no, n, d in keep:
        if n in conflict or n in done:
            continue
        done.add(n)
        lines.append(f"{pno}|{len(lines) + 1}|{n}|{('item ' + no + ': ' + d).replace('|', '/')[:200]}|0")
    out = {"doc": sha, "pages": doc.page_count, "agree": not diffs and bool(lines), "diffs": diffs,
           "held": ha + [{"number": c, "reason": "number printed with two descriptions"} for c in sorted(conflict)],
           "held_b": len(hb), "sections": {"0": label}, "rows": "\n".join(lines)}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "a": len(ra), "b": len(rb), "rows": len(lines), "diffs": diffs[:5],
                      "held": out["held"]}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:5])
