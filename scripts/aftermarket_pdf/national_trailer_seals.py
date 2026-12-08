"""National Oil Seals & Bearings Specifications Guide (catalog 430-SB, Feb 2021): seals of the Light Trailer guide.

usage: python3 -I national_trailer_seals.py <pdf> <out.json>

Scope: only the National seal numbers printed in the "Light Trailer Bearing and Seal Guide" table (Seal # / Seal Alt # /
OB Seal # columns, x ~300-415 on the guide page), i.e. seals for Dexter / AL-KO / Hayes / Fayette / Trailer Buddy light
trailer axles. Each number gets its row of the "Seals by Part Number" pages (Part Number | Shaft | Housing Bore | Outside
Diameter | Width | Material | Type) as the description. Axle makers / brake sizes are fitment and are only quoted in
the description ("listed for ... axles"), never stored as interchangeability. Bearing cup / cone numbers (industry
standard numbers) and the FM00x kits are not read.
Pass A: pymupdf text lines (number line followed by the spec lines); pass B: pdfplumber words on the number's baseline
band. Only seals whose inch dimensions, material and type agree in both passes are kept.
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

COLS = {"Seal #": (300, 338), "Seal Alt #": (338, 377), "OB Seal #": (377, 416)}
NUMRE = re.compile(r"^\d{6}A?$|^\d{5}$")


def guide_page(doc):
    for i, p in enumerate(doc):
        if "Light Trailer Bearing and Seal Guide" in p.get_text():
            return i
    raise SystemExit("guide page not found")


def guide_seals(page):
    seals, axles = {}, {}
    words = page.get_text("words")
    rows = {}
    for w in words:
        rows.setdefault(round(w[1]), []).append(w)
    for y, ws in rows.items():
        mk = " ".join(w[4] for w in sorted(ws, key=lambda w: w[0]) if 455 <= w[0] < 512 and not re.match(r"^[\d/x.]+$", w[4]))
        for w in ws:
            for col, (a, b) in COLS.items():
                if a <= w[0] < b and NUMRE.match(w[4]):
                    seals.setdefault(w[4], set()).add(col)
                    if mk:
                        axles.setdefault(w[4], set()).add(mk)
    return seals, axles


INCH = re.compile(r"^(\d+\.\d+)″")


def spec_a(doc, num, first):
    for i in range(first, doc.page_count):
        lines = [l.strip() for l in doc[i].get_text().split("\n")]
        for k, l in enumerate(lines):
            if l == num and k + 6 < len(lines):
                vals = []
                j = k + 1
                while len(vals) < 4 and j < len(lines):
                    m = INCH.match(lines[j])
                    if m:
                        vals.append(m.group(1))
                    elif re.match(r"^[\d.]+mm$", lines[j]):
                        pass
                    else:
                        break
                    j += 1
                while j < len(lines) and re.match(r"^[\d.]+mm$", lines[j]):
                    j += 1
                if len(vals) != 4 or j + 1 >= len(lines):
                    continue  # the by-specification pages print 3 values (shaft is the group heading)
                return i + 1, tuple(vals), lines[j], lines[j + 1]
    return None


def spec_b(pl, num, first):
    for i in range(first, len(pl.pages)):
        ws = pl.pages[i].extract_words()
        for h in [w for w in ws if w["text"] == num]:
            # inch values sit ~6 pt above the number's baseline ("2.250″/" over "57.150mm"); material and type on it
            span = [w for w in ws if h["x1"] < w["x0"] < h["x1"] + 260]
            vals = [INCH.match(w["text"]).group(1) for w in sorted(span, key=lambda w: w["x0"])
                    if -9 < w["top"] - h["top"] < 1 and INCH.match(w["text"])]
            rest = [w["text"] for w in sorted(span, key=lambda w: w["x0"]) if abs(w["top"] - h["top"]) < 3]
            if len(vals) != 4 or len(rest) < 2:
                continue
            return i + 1, tuple(vals), rest[0], rest[1]
    return None


def main(pdf, outp):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    pl = pdfplumber.open(pdf)
    gp = guide_page(doc)
    seals, axles = guide_seals(doc[gp])
    first = 13  # the part-number section starts well after the guide; search the whole rest of the book
    rows, held = [], []
    for n, num in enumerate(sorted(seals), 1):
        a, b = spec_a(doc, num, first), spec_b(pl, num, first)
        if not a or not b or a != b:
            held.append([num, "spec row not found or passes differ", a, b]); continue
        pg, (shaft, bore, od, width), mat, typ = a
        ax = ", ".join(sorted(axles.get(num, [])))
        d = ('Oil seal, shaft %s" x housing bore %s", O.D. %s", width %s", %s, type %s (listed in National\'s light trailer '
             'bearing and seal guide%s)') % (shaft, bore, od, width, mat, typ, (" for " + ax + " axles") if ax else "")
        rows.append("%d|%d|%s|%s|0" % (pg, n, num, d[:200]))
    out = {"doc": sha, "pages": doc.page_count, "agree": not held and bool(rows), "held": held, "guide_page": gp + 1,
           "sections": {"0": "National Oil Seals & Bearings Specifications Guide 430-SB (Feb 2021): seals listed in the Light Trailer Bearing and Seal Guide, with their Seals by Part Number specifications"},
           "rows": "\n".join(rows)}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "rows": len(rows), "held": held}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:3])
