"""Kodiak Trailer Components disc brake catalogue (2019, "187676_KODIAK Cat"): tables that have a part-number
column AND a description column.

Layouts read (found by their header row):

    PART #        | DESCRIPTION                                  (brake hoses, fittings, Red Eye, XL Pro Lube)
    REFERENCE #   | [ITEM] DESCRIPTION | [QTY] | [KODIAK] PART #  (caliper parts breakdowns)
    REFERENCE #   | ITEM DESCRIPTION | KODIAK 338 PART # | KODIAK 338 HD PART #   (two part columns)

A header row = a "PART" word followed by "#" (or "PART#") with a DESCRIPTION label on the same baseline (+-3 pt).
The table occupies the x-span from the header's first word to the next header on its right (or the page edge),
and runs down from the header until a vertical gap > 22 pt or the next header. Lines inside it are grouped by
baseline; a line whose part-number cell (nearest the PART # label centre, within 70 pt) is a Kodiak-style number
opens a row; a line without a number continues the description of the row above (wrapped cells). Reference
numbers ("1-A", "8*") and QTY cells are left out; "N/A" part cells are skipped.

Description = the printed description; section = the table title (nearest bold 10-14 pt line above the header
within the table span: "SPECIALTY HOSES", "FITTINGS", "DBC-338", "3/16" BRAKE HOSE - MALE ...") plus the part
column's own label when a table has two part columns ("KODIAK 338 HD PART #").

Kit tables (PART # | ROTOR | CALIPER | BRACKET ...), component tables without a DESCRIPTION column and fitment
tables (MODEL | YEAR | AXLE | BRAKE PAD #) are NOT read.

Pass A = pymupdf words, pass B = pdfplumber words; a row is kept only when both passes give the same
(number, description, section). A number printed with two different descriptions is held.

usage: python3 -I kodiak_desc_tables.py <pdf> <out.json> [first_printed_page]
"""
import json
import re
import sys

NUM = re.compile(r"^(?:(?=[A-Z0-9/.-]*\d)(?=[A-Z0-9/.-]*[A-Z])[A-Z0-9][A-Z0-9/.-]{3,30}|[A-Z]{2,}(?:-[A-Z0-9/]+)+)$")
REF = re.compile(r"^\d{1,2}(?:-[A-Z])?\*?$")
QTY = re.compile(r"^\d{1,2}$")


def lines_of(words, tol=2.5):
    """words: (x0, y0, x1, y1, text) -> list of lines (ymid, [words sorted by x])."""
    out = []
    for w in sorted(words, key=lambda w: ((w[1] + w[3]) / 2, w[0])):
        ym = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - ym) <= tol:
            out[-1][1].append(w)
        else:
            out.append([ym, [w]])
    return [(ym, sorted(ws, key=lambda w: w[0])) for ym, ws in out]


def headers(lines):
    H = []
    for ym, ws in lines:
        t = [w[4] for w in ws]
        parts = []
        for i, w in enumerate(ws):
            if w[4] == "PART#" or (w[4] == "PART" and i + 1 < len(ws) and ws[i + 1][4] == "#"):
                parts.append(i)
        if not parts or not any(x in ("DESCRIPTION",) for x in t):
            continue
        H.append((ym, ws, parts))
    return H


def split_header_groups(ws):
    """Split a header line into separate tables: a "REFERENCE" word always starts a table; a "PART" word starts a
    new table when the current table is a PART-first table that already has its DESCRIPTION label."""
    groups, cur = [], [ws[0]]
    for w in ws[1:]:
        t = [x[4] for x in cur]
        if (w[4] == "REFERENCE") or (w[4] in ("PART", "PART#") and t[0] in ("PART", "PART#") and "DESCRIPTION" in t):
            groups.append(cur)
            cur = [w]
        else:
            cur.append(w)
    groups.append(cur)
    return groups


def table_defs(lines, page_w, bands):
    defs = []
    for ym, ws in lines:
        for g in split_header_groups(ws):
            k = 0
            while k < len(g) and g[k][4] not in ("PART", "PART#", "REFERENCE"):
                k += 1
            g = g[k:]
            if not g:
                continue
            t = [w[4] for w in g]
            if "DESCRIPTION" not in t:
                continue
            pcols = []
            for i, w in enumerate(g):
                if w[4] == "PART#" or (w[4] == "PART" and i + 1 < len(g) and g[i + 1][4] == "#"):
                    # label = words of this column group: from previous gap > 12 pt up to "#"
                    j = i
                    while j > 0 and g[j][0] - g[j - 1][2] < 8 and g[j - 1][4] not in ("DESCRIPTION", "QTY", "#"):
                        j -= 1
                    end = i + (0 if w[4] == "PART#" else 1)
                    label = " ".join(x[4] for x in g[j:end + 1])
                    cx = (g[j][0] + g[end][2]) / 2
                    pcols.append((cx, label))
            if not pcols:
                continue
            desc = [w for w in g if w[4] == "DESCRIPTION"][0]
            qty = [w for w in g if w[4] == "QTY"]
            ref = [w for w in g if w[4] == "REFERENCE"]
            band = [b for b in bands if b[0] <= g[0][0] + 1 and b[2] >= g[0][2] - 1 and b[1] <= g[0][1] + 1
                    and b[3] >= g[0][3] - 1 and b[3] - b[1] < 40 and b[2] - b[0] > 60]
            if not band:
                continue  # header rows of these tables always sit in a filled header band
            band = min(band, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
            defs.append({"y": ym, "x0": band[0] - 1, "x1": band[2] + 1, "band_bottom": band[3], "pcols": pcols,
                         "desc_cx": (desc[0] + desc[2]) / 2, "qty_cx": ((qty[0][0] + qty[0][2]) / 2) if qty else None,
                         "has_ref": bool(ref), "words": g})
    return defs


def read_table(d, lines, defs, titles):
    ys = sorted(e["y"] for e in defs if e["y"] > d["y"] + 1 and e["x0"] < d["x1"] and e["x0"] >= d["x0"] - 50)
    stop_y = ys[0] - 4 if ys else 10 ** 6
    rows, last_y, cur = [], d["y"], None
    for ym, ws in lines:
        if ym <= d["y"] + 2 or ym >= stop_y:
            continue
        ws = [w for w in ws if w[0] >= d["x0"] and w[2] <= d["x1"] + 2]
        if not ws:
            continue
        gap = ym - last_y
        # number cells: one per part column
        cells = []
        used = set()
        for cx, label in d["pcols"]:
            best = None
            for k, w in enumerate(ws):
                if k in used:
                    continue
                c = (w[0] + w[2]) / 2
                if abs(c - cx) <= 70 and (NUM.match(w[4]) or w[4] == "N/A"):
                    if best is None or abs(c - cx) < abs((ws[best][0] + ws[best][2]) / 2 - cx):
                        best = k
            if best is not None:
                used.add(best)
                cells.append((ws[best][4], label))
        rest = [w for k, w in enumerate(ws) if k not in used]
        if d["has_ref"] and rest and REF.match(rest[0][4]) and rest[0][2] < d["desc_cx"] - 60:
            rest = rest[1:]
        if d["qty_cx"] is not None:
            rest = [w for w in rest if not (QTY.match(w[4]) and abs((w[0] + w[2]) / 2 - d["qty_cx"]) < 20)]
        text = " ".join(w[4] for w in rest).strip()
        if cells and gap <= 22:
            cur = {"cells": cells, "desc": text, "y": round(ym, 1)}
            rows.append(cur)
        elif not cells and cur is not None and text and gap <= 11.5:
            cur["desc"] = (cur["desc"] + " " + text).strip()  # wrapped cell (line spacing ~10 pt, rows ~13 pt)
        else:
            break
        last_y = ym
    # title: nearest title line above the header inside the span
    tl = [t for t in titles if t[1] < d["y"] - 2 and t[0] >= d["x0"] - 30 and t[0] < d["x1"] and d["y"] - t[1] < 250]
    title = max(tl, key=lambda t: t[1])[2] if tl else ""
    out = []
    multi = len(d["pcols"]) > 1
    for r in rows:
        for num, label in r["cells"]:
            if num == "N/A":
                continue
            sec = title + (" / " + label if multi else "")
            out.append((num, " ".join(r["desc"].split()), sec, r["y"]))
    return out


def titles_pymupdf(page):
    T = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if s["text"].strip()]
            if not sp:
                continue
            s0 = sp[0]
            txt0 = "".join(s["text"] for s in sp).strip()
            if 9.9 <= s0["size"] <= 14.5 and ("Bold" in s0["font"] or (txt0.startswith("(") and txt0.endswith(")"))):
                txt = " ".join("".join(s["text"] for s in sp).split())
                T.append((l["bbox"][0], l["bbox"][1], txt, l["bbox"][3]))
    # merge consecutive title lines of one heading (same x, <= 13 pt apart), plus a following non-bold "(Both Ends)" line
    T.sort(key=lambda t: (round(t[0]), t[1]))
    merged = []
    for t in T:
        if merged and abs(merged[-1][0] - t[0]) < 2 and 0 < t[1] - merged[-1][1] <= 13:
            merged[-1] = (merged[-1][0], t[1], merged[-1][2] + " " + t[2], t[3])
        else:
            merged.append(t)
    return merged


def page_rows_a(page):
    W = [(w[0], w[1], w[2], w[3], w[4]) for w in page.get_text("words")]
    L = lines_of(W)
    bands = [(r.x0, r.y0, r.x1, r.y1) for r in (dr["rect"] for dr in page.get_drawings() if dr.get("fill"))]
    defs = table_defs(L, page.rect.width, bands)
    titles = [(t[0], t[3], t[2]) for t in titles_pymupdf(page)]
    out = []
    for d in defs:
        out += read_table(d, L, defs, titles)
    return out, titles


def page_rows_b(pl_page, titles):
    W = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pl_page.extract_words(x_tolerance=1.5, keep_blank_chars=False)]
    L = lines_of(W)
    bands = [(r["x0"], r["top"], r["x1"], r["bottom"]) for r in pl_page.rects if r.get("fill")]
    defs = table_defs(L, float(pl_page.width), bands)
    out = []
    for d in defs:
        out += read_table(d, L, defs, titles)
    return out


def main():
    import pdfplumber
    import pymupdf
    pdf, outp = sys.argv[1], sys.argv[2]
    first = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    doc = pymupdf.open(pdf)
    pl = pdfplumber.open(pdf)
    agreed, diffs = [], []
    for i, page in enumerate(doc):
        a, titles = page_rows_a(page)
        b = page_rows_b(pl.pages[i], titles)
        ka = [(n, ds, s) for n, ds, s, _ in a]
        kb = [(n, ds, s) for n, ds, s, _ in b]
        for r in ka:
            (agreed if r in kb else diffs).append({"pdf_page": i + 1, "printed_page": first + i, "number": r[0],
                                                     "description": r[1], "section": r[2],
                                                     "pass": "both" if r in kb else "A"})
        for r in kb:
            if r not in ka:
                diffs.append({"pdf_page": i + 1, "printed_page": first + i, "number": r[0], "description": r[1],
                              "section": r[2], "pass": "B"})
    # a number printed with two different descriptions is held
    by = {}
    for r in agreed:
        by.setdefault(r["number"], set()).add(r["description"])
    rows, held, seen = [], [], set()
    for r in agreed:
        if len(by[r["number"]]) > 1:
            held.append(dict(r, reason="printed with different descriptions: " + " | ".join(sorted(by[r["number"]]))))
            continue
        if r["number"] in seen:
            continue
        seen.add(r["number"])
        rows.append(r)
    json.dump({"rows": rows, "held": held, "diffs": diffs}, open(outp, "w"), indent=1, ensure_ascii=False)
    print(len(rows), "rows,", len(held), "held,", len(diffs), "one-pass")


if __name__ == "__main__":
    main()
