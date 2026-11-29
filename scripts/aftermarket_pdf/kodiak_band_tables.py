"""Kodiak Trailer Components disc brake catalogue (2019, "187676_KODIAK Cat"): PART # tables with a DESCRIPTION column
whose cells wrap over several lines (calipers, caliper brackets, rotors), e.g.

    PART #     | DESCRIPTION                                                         | FINISH
    DBC-225-SS | 2-1/4" (Stainless Steel) piston. Loaded / Standard with stainless   | Stainless
               | steel / Backed friction pads.                                       | Steel

Cells are vertically centred, so lines are grouped into rows by the drawn row bands (alternating grey fills and the
horizontal rules between rows), not by baselines. Header row = a "PART" "#" pair with a DESCRIPTION label on the same
baseline; the other header labels (FIT, FINISH, BREAKDOWN, FITS SPINDLE, BOLT PATTERN) are columns too. Inside a band,
each run of words (split at gaps > 8 pt) goes to the column whose header centre is nearest to the run's centre.

A band must hold exactly one Kodiak-style number in the PART # column, otherwise it is held. Name =
"<table title>: <description>[; <column>: <value>]..." where the title is the text printed just above the table
(capital-letter heading lines only: "DISC BRAKE CALIPERS"; the mixed-case "Fits 3500-6000lb axles" note and marketing
lines are not part of the name). Kodiak's BREAKDOWN column ("See Page 42") and the FIT / FITS / SPINDLE columns
(fitment) are dropped. A cell line ending in "-" joins the next line without a space ("E-" / "Coated").
Names that differ only in letter case on two pages count as one name (the first page's form is kept).

Held: a band without exactly one part number (tab-split "H/S-99 ALKO-D-S"), a number read with two names, and rows
whose name would carry another maker's axle name ("AL-KO/Rockwell American", "Dexter or Lippert").

Pass A: pymupdf words + get_drawings. Pass B: pdfplumber words + rects / lines. Rows are kept only when both passes
give the same (page, number, name); a number read with two names is held.

usage: python3 -I kodiak_band_tables.py <pdf> <out.json> <first_printed_page>
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^(?=[A-Z0-9/.-]*\d)[A-Z]{1,4}(?:/[A-Z])?-[A-Z0-9/.-]{1,30}$")
SEG_GAP = 8.0
# bracket rows such as "For Rotor-133-8-9/8-5 AL-KO/Rockwell American" / "... Dexter or Lippert" name the axle maker the
# bracket suits: held, like the p31 BRAND column (wording decision pending with Larry)
OTHER_MAKERS = re.compile(r"AL-?KO|Rockwell|Dexter|Lippert", re.I)
DROP_COLS = {"BREAKDOWN", "SPINDLE"}  # BREAKDOWN = "See Page 42"; FIT / FITS / SPINDLE columns are fitment


def lines(words, tol=2.0):
    out = []
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        ym = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - ym) <= tol:
            out[-1][1].append(w)
        else:
            out.append([ym, [w]])
    return [(y, sorted(ws)) for y, ws in out]


def segments(ws):
    segs = []
    for w in ws:
        if segs and w[0] - segs[-1][-1][2] <= SEG_GAP:
            segs[-1].append(w)
        else:
            segs.append([w])
    return segs


def headers(words):
    """-> list of (top, bottom, [(label, x0, x1)])."""
    out = []
    for y, ws in lines(words):
        texts = [w[4] for w in ws]
        if "DESCRIPTION" not in texts:
            continue
        joined = " ".join(texts)
        if "PART #" not in joined and "PART#" not in joined:
            continue
        cols = []
        for seg in segments(ws):
            cols.append((" ".join(w[4] for w in seg), seg[0][0], seg[-1][2]))
        # keep from the PART # label rightwards (body text left of the table can share the baseline)
        k = next(i for i, c in enumerate(cols) if c[0].startswith("PART"))
        cols = cols[k:]
        out.append((min(w[1] for w in ws), max(w[3] for w in ws), cols))
    return out


def read_page(words, shapes, page_no):
    """words: (x0,y0,x1,y1,text); shapes: (x0,y0,x1,y1) of fills and horizontal rules."""
    rows, held = [], []
    for top, bottom, cols in headers(words):
        hx0, hx1 = cols[0][1], cols[-1][2]
        boxes = [s for s in shapes if s[0] <= hx0 and s[2] >= hx1 and s[1] <= top and s[3] - bottom > 15]
        if not boxes:
            held.append({"page": page_no, "why": "no table body found", "header": [c[0] for c in cols]})
            continue
        body = min(boxes, key=lambda s: (s[3], -s[0]))  # innermost body: the first to end below the header
        tbot, tx0, tx1 = body[3], body[0] - 1, body[2] + 1  # PART # cells start left of their label
        span = [s for s in shapes if s[0] <= tx0 + 8 and s[2] >= tx1 - 8]
        ys = sorted({round(e, 1) for s in span for e in (s[1], s[3]) if bottom - 1 < e <= tbot + 0.5})
        bounds = []
        for e in ys:
            if not bounds or e - bounds[-1] > 3.0:
                bounds.append(e)
        if not bounds or abs(bounds[-1] - tbot) > 3.0:
            bounds.append(tbot)
        title_ws = [w for w in words if top - 42 <= w[3] <= top - 3 and w[0] >= tx0 - 5 and w[2] <= tx1 + 60]
        title_lines = [" ".join(w[4] for w in ws) for _, ws in lines(title_ws)]
        # headings are printed in capitals; mixed-case lines above a table are marketing text or "Fits ..." notes
        title = " - ".join(t for t in title_lines if re.search("[A-Z]", t) and t == t.upper())
        centres = [((c[1] + c[2]) / 2, c[0]) for c in cols]
        for b0, b1 in zip(bounds, bounds[1:]):
            inside = [w for w in words if b0 - 0.5 <= (w[1] + w[3]) / 2 <= b1 + 0.5 and tx0 <= w[0] and w[2] <= tx1 + 1]
            if not inside:
                continue
            cells = {c[0]: [] for c in cols}
            for _, ws in lines(inside):
                for seg in segments(ws):
                    cx = (seg[0][0] + seg[-1][2]) / 2
                    label = min(centres, key=lambda c: abs(c[0] - cx))[1]
                    text = " ".join(w[4] for w in seg)
                    if cells[label] and cells[label][-1].endswith("-"):  # "E-" / "Coated" wrapped in the cell
                        cells[label][-1] += text
                    else:
                        cells[label].append(text)
            part_label = cols[0][0]
            nums = [t for t in cells[part_label] if NUM.match(t)]
            if len(nums) != 1 or len(cells[part_label]) != 1:
                held.append({"page": page_no, "why": "band without exactly one part number", "cells": cells})
                continue
            desc = re.sub(r"\s+", " ", " ".join(cells["DESCRIPTION"])).strip()
            if not desc:
                held.append({"page": page_no, "number": nums[0], "why": "empty description"})
                continue
            extra = []
            for label, _, _ in cols[1:]:
                if label == "DESCRIPTION" or label in DROP_COLS or label.startswith("FIT"):
                    continue
                v = re.sub(r"\s+", " ", " ".join(cells[label])).strip()
                if v:
                    extra.append(f"{label.lower()}: {v}")
            name = (f"{title}: " if title else "") + desc + "".join(f"; {e}" for e in extra)
            rows.append({"page": page_no, "number": nums[0], "description": name})
    return rows, held


def pass_a(path, first):
    doc = pymupdf.open(path)
    res = []
    for i, pg in enumerate(doc):
        words = [tuple(w[:5]) for w in pg.get_text("words")]
        shapes = []
        for d in pg.get_drawings():
            r = d["rect"]
            if d.get("fill") is not None or r.height < 1.5:
                shapes.append((r.x0, r.y0, r.x1, r.y1))
        res.append(read_page(words, shapes, first + i))
    return res


def pass_b(path, first):
    res = []
    with pdfplumber.open(path) as pdf:
        for i, pg in enumerate(pdf.pages):
            words = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"])
                     for w in pg.extract_words(x_tolerance=1.5, keep_blank_chars=False) if w.get("upright", True)]
            shapes = [(r["x0"], r["top"], r["x1"], r["bottom"]) for r in pg.rects if r.get("fill") or r["height"] < 1.5]
            shapes += [(ln["x0"], ln["top"], ln["x1"], ln["bottom"]) for ln in pg.lines if abs(ln["top"] - ln["bottom"]) < 1.5]
            res.append(read_page(words, shapes, first + i))
    return res


def main():
    path, dst, first = sys.argv[1], sys.argv[2], int(sys.argv[3])
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    ra, rb = pass_a(path, first), pass_b(path, first)
    a = {(r["page"], r["number"], r["description"]) for rs, _ in ra for r in rs}
    b = {(r["page"], r["number"], r["description"]) for rs, _ in rb for r in rs}
    held = [h for _, hs in ra for h in hs]
    agreed, disagreed = sorted(a & b), sorted(a ^ b)
    by_num, first_form = {}, {}
    for pg, num, desc in sorted(a | b):
        by_num.setdefault(num, set()).add(desc.lower())  # "Loaded Standard" (p8) = "Loaded standard" (p12)
        first_form.setdefault((num, desc.lower()), desc)
    agreed = [(pg, num, first_form[(num, desc.lower())]) for pg, num, desc in agreed]
    rows, seen = [], set()
    for pg, num, desc in agreed:
        if len(by_num[num]) > 1:
            held.append({"page": pg, "number": num, "why": "read with different names", "names": sorted(by_num[num])})
        elif OTHER_MAKERS.search(desc):
            held.append({"page": pg, "number": num, "why": "name would carry another maker's axle name (wording decision)",
                         "desc": desc})
        elif num not in seen:
            seen.add(num)
            rows.append({"page": pg, "number": num, "description": desc})
    json.dump({"doc": sha, "pages": len(pymupdf.open(path)), "rows": rows, "held": held,
               "disagreed": [list(x) for x in disagreed], "agreed": len(agreed)}, open(dst, "w"), indent=1,
              ensure_ascii=False)
    print(json.dumps({"rows": len(rows), "held": len(held), "disagreed": len(disagreed), "agreed": len(agreed)}))


if __name__ == "__main__":
    main()
