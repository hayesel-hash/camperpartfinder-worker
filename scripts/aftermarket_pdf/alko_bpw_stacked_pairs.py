"""AL-KO "Zusatzkatalog ... Referenz BPW Fahrzeugtechnik" (2018): stacked Bestell-Nr. / Referenz-Nr. cells of the axle tables.

alko_bpw_reference_pairs.py reads pairs printed on ONE baseline (Bestell-Nr. then Referenz-Nr. to its right). The braked-axle
tables of printed pp 56, 58 (Gummifederachsen SWING) and 74, 76, 78 (Drehstabfederachsen RONDO) print each pair as a two-line
cell instead: the AL-KO order number (7 digits) on the first line and the BPW reference number (e.g. 46.21.379.601) directly
below it, left edges within 2.5 pt, 6-14 pt lower. One cell per wheel-connection column, six or four columns per row.

The column each cell stands in is read from the diagonal headers exactly as alko_bpw_column_attributes.py does ("Bestell-Nr./ |
Referenz-Nr. | gemäß Radanschluss | CB 1054 | 4/ø100/60°"): the cell's Bestell-Nr. and Referenz-Nr. words must each sit under
one header start of the right kind and both headers must read the same. The ERSTE / ZWEITE ACHSE bar is returned for the table
only (it does not line up with the columns, see alko_bpw_column_attributes.py); the column position ("4 of 6") is kept.

Brake-rod table (printed p113, "Bremsgestänge M 10 / M 12"): each column's diagonal label stands LEFT of its "Bestell-Nr./"
header ("<700 mm | Bestell-Nr./ | Referenz-Nr."), the two horizontal group labels ("Bremsgestänge M 10 (Anschluss gemäß
Verbindungseinrichtung)") stand over equal blocks of columns, and each row starts with its "FL [mm]" range ("1400-1500").
brake_rod_attributes() reads that layout: B header 15-25 pt right of the cell, R header 5-15 pt right of the B header, the
diagonal label 5-15 pt left of the B header; the columns sorted by x are split into equal contiguous blocks, one per group label,
and each label's centre must lie inside its block; the FL range is the first word on the Bestell-Nr. baseline.

Wide one-line pairs (printed pp 68-72, 84-88 single-column axle tables "Bestell-Nr. CS 2106 ø160/6/ø205 | Referenz-Nr. CS 2106 ...",
p116 Klemmschalen "Bestell-Nr. Einachser | Referenz-Nr. Einachser | Bestell-Nr. Tandem | Referenz-Nr. Tandem"): the Referenz-Nr. is on
the Bestell-Nr.'s baseline but 40-130 pt to its right with no word between them (alko_bpw_reference_pairs.py stops at 40 pt).
wide_pairs() reads them; the Bestell-Nr. and Referenz-Nr. words must each sit under one header of their kind (header left edge
-10..+20 pt from the word) and both headers must give the same attribute (at least 4 characters). A cell printed "–" breaks the
pair. Bare "Bestell-Nr." / "Referenz-Nr." headers under "Bremsgestänge M 10 / M 12" group labels (printed p112, rows by LG [mm]) take
the nearest group label (its centre at most half as far as any other) and the row's LG value. A number paired with two different
numbers anywhere is held; the same pair printed on several rows is one claim, with every
row kept.

Pages whose column labels stand left of the header in other layouts (printed pp 38, 50-51 Zugösen / Auflageböcke) are not
read: their cells are returned as held.

Two independent passes must agree on (printed page, Bestell-Nr., Referenz-Nr.): A pymupdf words, B pdfplumber extract_words.
A number used in two different pairs (either side) is held. Page images are checked by eye.

Usage: python3 -I alko_bpw_stacked_pairs.py <pdf> <first_printed_page> <out.json>
"""
import json
import os
import re
import sys

import pdfplumber
import pymupdf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alko_bpw_column_attributes import groups, sp  # noqa: E402

BEST = re.compile(r"^\d{7}$")
REF = re.compile(r"^\d{2}\.\d{2,4}\.\d{2,3}\.\d{2,3}(?:\.\d)?$")
AXLE_ATTR = re.compile(r"^gemäß Radanschluss [CD]B \d{3,4} \| \d/ø\d{3}/(?:60°|R12)$")


START = re.compile(r"^(Bestell|Referenz)-Nr(?:\.|/\.)\s*/?\s*")


def headers(page):
    """Diagonal column headers as in alko_bpw_column_attributes.headers(); also accepts the label printed "Bestell-Nr/."
    (printed p76, first column)."""
    rot = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            if abs(l["dir"][1]) > 0.1:
                t = sp("".join(s["text"] for s in l["spans"]))
                if t:
                    rot.append((l["bbox"][0], t, l["bbox"][1], l["bbox"][3]))
    rot.sort()
    starts = [r for r in rot if START.match(r[1])]
    out = []
    for s in starts:
        # members: diagonal lines of the same header band (vertical overlap), so drawing labels elsewhere on the page
        # ("G", "FL" in the p112 sketch) never join a header
        members = [r[1] for r in rot if s[0] < r[0] < s[0] + 35 and r not in starts and r[2] < s[3] and r[3] > s[2]]
        out.append({"x0": s[0], "kind": "B" if s[1].startswith("Bestell") else "R",
                    "attr": sp(" ".join([START.sub("", s[1])] + members)), "y0": s[2], "y1": s[3]})
    return out


def stacked(words):
    """words: (x0, top, x1, bottom, text). Returns [(bestell_word, referenz_word)] for two-line cells."""
    out = []
    for r in words:
        if not REF.match(r[4]):
            continue
        # a Referenz-Nr. with a 7-digit number just left of it on its own baseline is a one-line pair (other reader)
        left = [v for v in words if abs(v[3] - r[3]) < 1.5 and v[2] <= r[0] + 0.5 and r[0] - v[2] < 40]
        if left and BEST.match(max(left, key=lambda v: v[2])[4]):
            continue
        above = [v for v in words if BEST.match(v[4]) and abs(v[0] - r[0]) < 2.5 and 6 < r[3] - v[3] < 14]
        if len(above) == 1:
            out.append((above[0], r))
    return out


FL = re.compile(r"^\d{4}-\d{4}$")


def brake_rod_attributes(page, words, cells):
    """Column / row attributes for the p113 brake-rod table layout, or {} when the page is not that layout.
    cells: [(bestell_word, referenz_word)]. Returns {bestell_text: (attribute, (col, ncols)) or 'why'}."""
    glabels = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = sp("".join(s["text"] for s in l["spans"]))
            if abs(l["dir"][1]) < 0.1 and re.match(r"^Bremsgestänge M \d+$", t):
                sub = [sp("".join(s["text"] for s in m["spans"])) for bb in page.get_text("dict")["blocks"] for m in bb.get("lines", [])
                       if abs(m["dir"][1]) < 0.1 and 0 < m["bbox"][1] - l["bbox"][1] < 12 and m["bbox"][0] < l["bbox"][2]
                       and m["bbox"][2] > l["bbox"][0]]
                glabels.append(((l["bbox"][0] + l["bbox"][2]) / 2, " ".join([t] + sub)))
    if not glabels:
        return {}
    rot = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            if abs(l["dir"][1]) > 0.1:
                t = sp("".join(s["text"] for s in l["spans"]))
                if t:
                    rot.append((l["bbox"][0], t))
    bh = sorted(x for x, t in rot if START.match(t) and t.startswith("Bestell"))
    rh = [x for x, t in rot if START.match(t) and t.startswith("Referenz")]
    cols = sorted({round(c[0][0]) for c in cells})
    glabels.sort()
    out = {}
    if not cols or len(cols) % len(glabels):
        return {c[0][4]: "columns do not split evenly under the group labels" for c in cells}
    per = len(cols) // len(glabels)
    blocks = [cols[i * per:(i + 1) * per] for i in range(len(glabels))]
    for (cx, _), blk in zip(glabels, blocks):
        if not (blk[0] <= cx <= blk[-1] + 50):
            return {c[0][4]: "group label not over its block of columns" for c in cells}
    for b, r in cells:
        x = round(b[0])
        hb = [h for h in bh if 15 <= h - b[0] <= 25]
        if len(hb) != 1:
            out[b[4]] = "no single Bestell-Nr. header"; continue
        hr = [h for h in rh if 5 <= h - hb[0] <= 15]
        lab = [t for xx, t in rot if 5 <= hb[0] - xx <= 15 and not START.match(t)]
        fl = [w[4] for w in words if abs(w[3] - b[3]) < 1.5 and w[2] < cols[0] and FL.match(w[4])]
        if len(hr) != 1 or len(lab) != 1 or len(fl) != 1:
            out[b[4]] = "header / label / FL not found once (%d / %d / %d)" % (len(hr), len(lab), len(fl)); continue
        gi = next(i for i, blk in enumerate(blocks) if x in blk)
        out[b[4]] = ("%s, %s, FL [mm] %s" % (glabels[gi][1], lab[0], fl[0]), (cols.index(x) + 1, len(cols)))
    return out


def wide_pairs(words):
    """Same-baseline pairs 40-130 pt apart with no word between them. Returns [(bestell_word, referenz_word)]."""
    out = []
    for r in words:
        if not REF.match(r[4]):
            continue
        left = [v for v in words if abs(v[3] - r[3]) < 1.5 and v[2] <= r[0] + 0.5]
        if not left:
            continue
        v = max(left, key=lambda v: v[2])
        if BEST.match(v[4]) and 40 <= r[0] - v[2] <= 130:
            out.append((v, r))
    return out


def group_labels(page):
    """Horizontal "Bremsgestänge M nn" labels with the line printed under them: [(centre x, text)]."""
    d = page.get_text("dict")["blocks"]
    out = []
    for b in d:
        for l in b.get("lines", []):
            t = sp("".join(s["text"] for s in l["spans"]))
            if abs(l["dir"][1]) < 0.1 and re.match(r"^Bremsgestänge M \d+$", t):
                sub = [sp("".join(s["text"] for s in m["spans"])) for bb in d for m in bb.get("lines", [])
                       if abs(m["dir"][1]) < 0.1 and 0 < m["bbox"][1] - l["bbox"][1] < 12 and m["bbox"][0] < l["bbox"][2]
                       and m["bbox"][2] > l["bbox"][0]]
                out.append(((l["bbox"][0] + l["bbox"][2]) / 2, " ".join([t] + sub)))
    return out


def wide_rows(page, first_pi, words, heading):
    hdr = headers(page)
    glabels = group_labels(page)
    lg_label = any(abs(l["dir"][1]) > 0.1 and sp("".join(s["text"] for s in l["spans"])) == "LG [mm]"
                   for b in page.get_text("dict")["blocks"] for l in b.get("lines", []))
    res = {}
    lines = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = sp("".join(s["text"] for s in l["spans"]))
            if abs(l["dir"][1]) < 0.1 and re.match(r"^[A-ZÄÖÜ][a-zäöüß]+ ", t) and len(t.split()) >= 3:
                lines.append((l["bbox"][3], t))
    for b, r in wide_pairs(words):
        hb = [h for h in hdr if h["kind"] == "B" and -10 <= h["x0"] - b[0] <= 20]
        hr = [h for h in hdr if h["kind"] == "R" and -10 <= h["x0"] - r[0] <= 20]
        why = ""
        x_first = min([h["x0"] for h in hdr] or [b[0]])
        line = sorted((w for w in words if abs(w[3] - b[3]) < 1.5), key=lambda w: w[0])
        lead = " ".join(w[4] for w in line if w[2] < x_first - 2)
        group_attr = ""
        if len(hb) == 1 and len(hr) == 1 and hb[0]["attr"] == "" and hr[0]["attr"] == "" and glabels and lg_label:
            # bare "Bestell-Nr." / "Referenz-Nr." headers under a "Bremsgestänge M nn" group label (printed p112): the nearest
            # label centre to the pair, at most half as far as any other label; row = its LG [mm] length
            mid = (b[0] + r[2]) / 2
            d = sorted((abs(cx - mid), t) for cx, t in glabels)
            lg = [w[4] for w in line if w[2] < x_first - 2 and re.match(r"^\d{3,4}$", w[4])]
            if (len(d) == 1 or d[0][0] * 2 <= d[1][0]) and len(lg) == 1:
                group_attr = "%s, LG [mm] %s" % (d[0][1], lg[0])
        if len(hb) != 1 or len(hr) != 1:
            why = "no single header over the pair (%d / %d)" % (len(hb), len(hr))
        elif group_attr:
            pass
        elif hb[0]["attr"] != hr[0]["attr"] or len(hb[0]["attr"]) < 4:
            why = "Bestell / Referenz headers differ or give no attribute"
        hdr_bottom = max([0] + [w[3] for w in words if w[4] in ("Bestell-Nr.", "Referenz-Nr.")])
        sect = [t for y, t in lines if hdr_bottom < y < b[1]]
        key = (first_pi, b[4], r[4])
        attr = "" if why else (group_attr or hb[0]["attr"])
        row = {"lead": lead, "line": " ".join(w[4] for w in line), "column_attribute": attr, "section": sect[-1] if sect else ""}
        if key in res:
            res[key]["rows"].append(row)
            if why:
                res[key]["held"] = why
            if attr and attr not in res[key]["column_attribute"].split(" / "):
                res[key]["column_attribute"] += " / " + attr
            continue
        res[key] = {"bestell_nr": b[4], "referenz_nr": r[4], "heading": sp(heading), "layout": "wide",
                    "column_attribute": attr, "section": sect[-1] if sect else "", "rows": [row], "held": why}
    return res


def pass_a(path, first):
    doc = pymupdf.open(path)
    res = {}
    for pi, page in enumerate(doc):
        text = page.get_text()
        if "Bestell-Nr." not in text or "Referenz-Nr." not in text:
            continue
        words = [tuple(w[:5]) for w in page.get_text("words")]
        heading = " ".join(s["text"].strip() for b in page.get_text("dict")["blocks"] for l in b.get("lines", [])
                           for s in l["spans"] if s["size"] >= 18 and s["bbox"][1] < 150 and s["text"].strip())
        for (_, bn, rn), v in wide_rows(page, pi, words, heading).items():
            res[(pi + first, bn, rn)] = {**v, "printed_page": pi + first, "pdf_page": pi + 1}
        prs = stacked(words)
        if not prs:
            continue
        hdr = headers(page)
        lab, _ = groups(page)
        bstarts = sorted(h["x0"] for h in hdr if h["kind"] == "B")
        rod = brake_rod_attributes(page, words, prs)
        for b, r in prs:
            if rod:
                v = rod[b[4]]
                line_b = " ".join(w[4] for w in sorted((w for w in words if abs(w[3] - b[3]) < 1.5), key=lambda w: w[0]))
                line_r = " ".join(w[4] for w in sorted((w for w in words if abs(w[3] - r[3]) < 1.5), key=lambda w: w[0]))
                res[(pi + first, b[4], r[4])] = {
                    "printed_page": pi + first, "pdf_page": pi + 1, "bestell_nr": b[4], "referenz_nr": r[4],
                    "heading": sp(heading), "column_attribute": "" if isinstance(v, str) else v[0],
                    "column_position": None if isinstance(v, str) else list(v[1]), "table_groups": [],
                    "row_bestell_line": line_b, "row_referenz_line": line_r, "layout": "brake_rod",
                    "x_bestell": round(b[0], 1), "dy": round(r[3] - b[3], 1), "held": v if isinstance(v, str) else ""}
                continue
            # the cell's Bestell-Nr. sits under a "Bestell-Nr./" header start; its "Referenz-Nr." header is the next diagonal
            # line of the same label, 5-15 pt further right (both words of the cell share one left edge)
            hb = [h for h in hdr if h["kind"] == "B" and -3 <= h["x0"] - b[0] <= 16]
            hr = [h for h in hdr if h["kind"] == "R" and len(hb) == 1 and 5 <= h["x0"] - hb[0]["x0"] <= 15]
            why = ""
            if len(hb) != 1 or len(hr) != 1:
                why = "no single diagonal header over the cell (%d / %d)" % (len(hb), len(hr))
            elif hb[0]["attr"] != hr[0]["attr"] or not hb[0]["attr"]:
                why = "Bestell / Referenz headers differ or give no attribute"
            elif not AXLE_ATTR.match(hb[0]["attr"]):
                why = "header attribute is not a wheel-connection column (%s)" % hb[0]["attr"]
            line_b = " ".join(w[4] for w in sorted((w for w in words if abs(w[3] - b[3]) < 1.5), key=lambda w: w[0]))
            line_r = " ".join(w[4] for w in sorted((w for w in words if abs(w[3] - r[3]) < 1.5), key=lambda w: w[0]))
            res[(pi + first, b[4], r[4])] = {
                "printed_page": pi + first, "pdf_page": pi + 1, "bestell_nr": b[4], "referenz_nr": r[4],
                "heading": sp(heading), "column_attribute": "" if why else hb[0]["attr"],
                "column_position": [bstarts.index(hb[0]["x0"]) + 1, len(bstarts)] if not why else None,
                "table_groups": [lab[k] for k in ("ERSTE", "ZWEITE") if k in lab],
                "row_bestell_line": line_b, "row_referenz_line": line_r,
                "x_bestell": round(b[0], 1), "dy": round(r[3] - b[3], 1), "held": why}
    return res


def pass_b(path, first):
    res = set()
    with pdfplumber.open(path) as pdf:
        for pi, page in enumerate(pdf.pages):
            words = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in page.extract_words()]
            for b, r in stacked(words) + wide_pairs(words):
                res.add((pi + first, b[4], r[4]))
    return res


def read(path, first):
    a = pass_a(path, first)
    b = pass_b(path, first)
    agreed = [a[k] for k in sorted(a) if k in b]
    only_a = sorted(k for k in a if k not in b)
    only_b = sorted(k for k in b if k not in a)
    # a number in two different pairs is held (either side)
    from collections import Counter
    cb = Counter(r["bestell_nr"] for r in agreed)
    cr = Counter(r["referenz_nr"] for r in agreed)
    for r in agreed:
        if not r["held"] and (cb[r["bestell_nr"]] > 1 or cr[r["referenz_nr"]] > 1):
            r["held"] = "number printed in more than one pair"
    return agreed, only_a, only_b


if __name__ == "__main__":
    agreed, only_a, only_b = read(sys.argv[1], int(sys.argv[2]))
    json.dump({"rows": agreed, "only_a": only_a, "only_b": only_b}, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
    ok = [r for r in agreed if not r["held"]]
    print(json.dumps({"agreed": len(agreed), "resolved": len(ok), "held": len(agreed) - len(ok),
                      "only_a": len(only_a), "only_b": len(only_b),
                      "pages": sorted({r["printed_page"] for r in ok})}))
