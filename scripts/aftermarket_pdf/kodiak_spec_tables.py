"""Kodiak Trailer Components disc brake catalogue (2019): component tables whose FIRST column is PART #.

    STAINLESS STEEL HUBS                                         <- bold table title (10-15 pt)
    PART #        | FITS | SPINDLE | BOLT PATTERN | DESCRIPTION   <- header row in a filled band
    H-84545-SS-S  | 3,500 lb axles | #84 | 5 on 4.5 | ...

Only tables in which EVERY data line starts with a Kodiak-style number (a letter first, with "-" or "/" in it:
RTR-10-D, CMB-10-U-SS, R/H-LB-1.69, H-42655-SS-S) are read. A table with any wrapped / vertically centred cell
line (a line with no number of its own) is held whole, because those cells cannot be given to a row without
guessing. Tables keyed by industry bearing / seal numbers (25580, 14125A, 22333TBN) are therefore never read as
Kodiak parts. Set tables (PART # | ROTOR | CALIPER | BRACKET) are left to kodiak_kit_tables.py.

Cells are given to the header label whose centre is nearest; description = "<title>: label value; label value ..."
with labels as printed (AL-KO range-table precedent).

Pass A = pymupdf words, pass B = pdfplumber words; then every agreed row is re-read by tesseract from a 300 dpi crop
of its printed line (the number must appear exactly).

usage: python3 -I kodiak_spec_tables.py <pdf> <out.json> [first_printed_page]
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kodiak_desc_tables import lines_of  # noqa: E402

KNUM = re.compile(r"^[A-Z][A-Z0-9]*[-/][A-Z0-9./-]+$")


def labels_of(ws):
    out = []
    for w in ws:
        if out and w[0] - out[-1][1] < 8:
            p = out.pop()
            out.append((p[0], w[2], p[2] + " " + w[4]))
        else:
            out.append((w[0], w[2], w[4]))
    return [(" ".join(t.split()), (a + b) / 2) for a, b, t in out]


def defs_of(lines, bands):
    out = []
    for ym, ws in lines:
        for i, w in enumerate(ws):
            if not (w[4] == "PART" and i + 1 < len(ws) and ws[i + 1][4] == "#"):
                continue
            band = [b for b in bands if b[0] <= w[0] + 1 and b[2] >= w[2] - 1 and b[1] <= w[1] + 1 and b[3] >= w[3] - 1
                    and b[3] - b[1] < 40 and b[2] - b[0] > 60]
            if not band:
                continue
            b = min(band, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
            inb = [x for x in ws if x[0] >= b[0] - 1 and x[2] <= b[2] + 1]
            if inb[0] is not w:
                continue  # PART # must be the first column
            labs = labels_of(inb)
            if labs[0][0] != "PART #" or len(labs) < 2:
                continue
            names = {l[0] for l in labs}
            if "CALIPER" in names and "BRACKET" in names:
                continue  # set table
            out.append({"y": ym, "x0": b[0] - 1, "x1": b[2] + 1, "labels": labs[1:], "part_cx": labs[0][1]})
    return out


def read(lines, d, stop_y):
    rows, last_y, wrapped = [], d["y"], False
    for ym, ws in lines:
        if ym <= d["y"] + 2 or ym >= stop_y:
            continue
        ws = [w for w in ws if w[0] >= d["x0"] and w[2] <= d["x1"]]
        if not ws:
            continue
        if ym - last_y > 26:
            break
        last_y = ym
        first = ws[0]
        if not KNUM.match(first[4]) or first[0] > d["part_cx"] + 10:
            wrapped = True
            continue
        cells = {}
        for w in ws[1:]:
            cx = (w[0] + w[2]) / 2
            lab = min(d["labels"], key=lambda l: abs(l[1] - cx))[0]
            cells.setdefault(lab, []).append(w[4])
        rows.append({"number": first[4], "cells": [(l[0], " ".join(cells.get(l[0], []))) for l in d["labels"]],
                     "y": ym})
    return rows, wrapped


def titles(page):
    T = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if s["text"].strip()]
            if sp and 9.9 <= sp[0]["size"] <= 15 and "Bold" in sp[0]["font"]:
                T.append((l["bbox"][0], l["bbox"][3], " ".join("".join(s["text"] for s in sp).split())))
    return T


def page_rows(lines, bands, T):
    D = defs_of(lines, bands)
    out = []
    for d in D:
        below = sorted(e["y"] for e in D if e["y"] > d["y"] + 1 and e["x0"] < d["x1"] and e["x1"] > d["x0"])
        stop = below[0] - 4 if below else 10 ** 6
        tl = [t for t in T if t[1] < d["y"] and d["y"] - t[1] < 150 and d["x0"] - 40 <= t[0] < d["x1"]
              and not KNUM.match(t[2])]
        title = max(tl, key=lambda t: t[1])[2] if tl else ""
        rows, wrapped = read(lines, d, stop)
        for r in rows:
            vals = "; ".join(f"{l.lower()} {v}" for l, v in r["cells"] if v)
            out.append({"number": r["number"], "description": f"{title}: {vals}" if title else vals,
                        "hold": "table has wrapped / centred cell lines" if wrapped else None,
                        "y": r["y"], "x0": d["x0"], "x1": d["x1"]})
    return out


def main():
    import pdfplumber
    import pymupdf
    import pytesseract
    from PIL import Image
    pdf, outp = sys.argv[1], sys.argv[2]
    first = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    doc, pl = pymupdf.open(pdf), pdfplumber.open(pdf)
    rows, held, diffs = [], [], []
    for i, page in enumerate(doc):
        T = titles(page)
        La = lines_of([(w[0], w[1], w[2], w[3], w[4]) for w in page.get_text("words")])
        Ba = [(r.x0, r.y0, r.x1, r.y1) for r in (dr["rect"] for dr in page.get_drawings() if dr.get("fill"))]
        pp = pl.pages[i]
        Lb = lines_of([(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pp.extract_words(x_tolerance=1.5)])
        Bb = [(r["x0"], r["top"], r["x1"], r["bottom"]) for r in pp.rects if r.get("fill")]
        A, B = page_rows(La, Ba, T), page_rows(Lb, Bb, T)
        kb = {(r["number"], r["description"], r["hold"]) for r in B}
        for r in A:
            base = {"pdf_page": i + 1, "printed_page": first + i, "number": r["number"], "description": r["description"]}
            if (r["number"], r["description"], r["hold"]) not in kb:
                diffs.append(base)
                continue
            if r["hold"]:
                held.append(dict(base, reason=r["hold"]))
                continue
            pix = page.get_pixmap(dpi=300, clip=pymupdf.Rect(r["x0"], r["y"] - 7, r["x1"], r["y"] + 7))
            txt = pytesseract.image_to_string(Image.frombytes("RGB", (pix.width, pix.height), pix.samples),
                                              config="--psm 7")
            if r["number"] not in re.sub(r"\s+", "", txt).upper():
                held.append(dict(base, reason="OCR of the printed row did not show the number", ocr=" ".join(txt.split())))
                continue
            rows.append(base)
    by = {}
    for r in rows:
        by.setdefault(r["number"], set()).add(r["description"])
    keep, seen = [], set()
    for r in rows:
        if len(by[r["number"]]) > 1:
            held.append(dict(r, reason="printed with different descriptions"))
        elif r["number"] not in seen:
            seen.add(r["number"])
            keep.append(r)
    json.dump({"rows": keep, "held": held, "diffs": diffs}, open(outp, "w"), indent=1, ensure_ascii=False)
    print(len(keep), "rows,", len(held), "held,", len(diffs), "one-pass")


if __name__ == "__main__":
    main()
