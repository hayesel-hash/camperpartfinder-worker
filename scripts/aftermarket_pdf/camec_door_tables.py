"""Reader for the Camec catalogue DOORS section specification tables (printed pp 217-221: Odyssey / Odyssey Premium
doors): a bold table title ("ODYSSEY PREMIUM 2RC DOOR") over a header row CODE | SIZE | INFILL | HINGE | VENT | FRAME
[| BLIND | KEYLESS] and one row per door code, every cell centred under its header, empty cells allowed (VENT, BLIND,
KEYLESS), some rows printed twice.

Row = a line whose first word is a six-digit code under the CODE header; the words on its baseline are cut into cells at
gaps > 5 pt and each cell goes to the header whose centre is nearest (it must be closer than half the distance to the
neighbouring header, otherwise the row is held).  Description = table title + "label value" for each filled cell, in
header order (the AL-KO range-table precedent).  A code printed twice with the same cells is one row; with different
cells it is held.  The table ends at the first line under the header that does not start with a code.
  pass A: pymupdf words;  pass B: pdfplumber words (x_tolerance 1.5).  Only rows both passes give identically are kept.
usage: python3 -I camec_door_tables.py <pdf> <out.json> "<document label>" <printed number of pdf page 1> <pages>"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

CODE = re.compile(r"^0\d{5}$")
LABELS = ("CODE", "SIZE", "INFILL", "INFIL", "HINGE", "VENT", "FRAME", "BLIND", "KEYLESS")


def group_lines(W):
    W = sorted(W, key=lambda w: ((w[1] + w[3]) / 2, w[0]))
    lines = []
    for w in W:
        yc = (w[1] + w[3]) / 2
        if lines and abs(lines[-1][0] - yc) < 2:
            lines[-1][1].append(w)
        else:
            lines.append([yc, [w]])
    for l in lines:
        l[1].sort(key=lambda w: w[0])
    return lines


def tables(W, bold):
    lines = group_lines(W)
    out, held = [], []
    for li, (yc, ws) in enumerate(lines):
        for ci, w in enumerate(ws):
            left = False
            if w[4] == "CODE":
                band = ws[ci + 1:]
            elif w[4] == "PART":
                # Aero door table (printed p222): "PART" / "NO." stacked, labels on one line between them, cells
                # left-aligned under the labels
                below = [v for yy, vv in lines[li + 1:li + 3] for v in vv if v[4] == "NO." and abs(v[0] - w[0]) < 1.5]
                if not below:
                    continue
                band = sorted([v for yy, vv in lines[li:li + 3] for v in vv if v[0] > w[2] and abs((v[1] + v[3]) / 2 - (w[1] + below[0][3]) / 2) < 4],
                              key=lambda v: v[0])
                w = (w[0], w[1], max(w[2], below[0][2]), below[0][3], "CODE")
                yc = (w[1] + w[3]) / 2
                left = True
            else:
                continue
            hdr = [w]
            for v in band:
                if v[4] in LABELS and v[0] - hdr[-1][2] < 60 and v[4] not in [h[4] for h in hdr]:
                    hdr.append(v)
                elif v[4] in LABELS:
                    break  # a repeated label starts the next table on the same line
            if len(hdr) < 4:
                continue
            x0, x1 = hdr[0][0] - 8, hdr[-1][2] + 25
            nxt = [v[0] for v in ws if v[4] in ("CODE", "PART") and v[0] > hdr[-1][2]]
            if nxt:
                x1 = min(x1, min(nxt) - 2)
            cen = [((h[0] + h[2]) / 2, h[4]) for h in hdr]
            # title: nearest bold line above the header inside the table's x-range
            tl = [b for b in bold if b[1] < yc and yc - b[1] < (120 if left else 40) and b[0] >= x0 - 15 and b[0] < x1]
            title = max(tl, key=lambda b: b[1])[2] if tl else None
            rows = {}
            for yc2, ws2 in lines[li + 1:]:
                if yc2 <= max(yc + 4, w[3]):  # the stacked "NO." line belongs to the header
                    continue
                cells_w = [v for v in ws2 if x0 <= (v[0] + v[2]) / 2 <= x1]
                if not cells_w:
                    continue
                if not CODE.match(cells_w[0][4]) or abs((cells_w[0][0] + cells_w[0][2]) / 2 - cen[0][0]) > 25:
                    break
                if left:  # left-aligned cells: each word goes to the last header starting at or left of it
                    vals = {}
                    for v in cells_w[1:]:
                        k = max(i for i, h in enumerate(hdr) if h[0] - 2 <= v[0])
                        vals[hdr[k][4]] = (vals.get(hdr[k][4], "") + " " + v[4]).strip()
                    code = cells_w[0][4]
                    key = tuple((h, vals.get(h, "")) for _, h in cen[1:])
                    if "CODE" in vals:
                        held.append((code, "word under the code column")); continue
                    if code in rows and rows[code] != key:
                        held.append((code, "printed twice with different cells")); rows[code] = None; continue
                    rows.setdefault(code, key)
                    continue
                cells = [[cells_w[1]]] if len(cells_w) > 1 else []
                for v in cells_w[2:]:
                    if v[0] - cells[-1][-1][2] > 5:
                        cells.append([v])
                    else:
                        cells[-1].append(v)
                vals, bad = {}, None
                for c in cells:
                    cc = (c[0][0] + c[-1][2]) / 2
                    k = min(range(1, len(cen)), key=lambda i: abs(cen[i][0] - cc))
                    gap = min(abs(cen[k][0] - cen[j][0]) for j in range(len(cen)) if j != k)
                    if abs(cen[k][0] - cc) > gap / 2 or cen[k][1] in vals:
                        bad = "cell %r not under one header" % " ".join(x[4] for x in c); break
                    vals[cen[k][1]] = " ".join(x[4] for x in c)
                code = cells_w[0][4]
                if bad:
                    held.append((code, bad)); continue
                key = tuple((h, vals.get(h, "")) for _, h in cen[1:])
                if code in rows and rows[code] != key:
                    held.append((code, "printed twice with different cells")); rows[code] = None; continue
                rows.setdefault(code, key)
            out.append((title, [h for _, h in cen], {k: v for k, v in rows.items() if v is not None}))
    return out, held


def bold_lines_a(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if s["text"].strip()]
            if sp and all("Bold" in s["font"] for s in sp):
                out.append((l["bbox"][0], (l["bbox"][1] + l["bbox"][3]) / 2, " ".join("".join(s["text"] for s in sp).split())))
    return out


def bold_lines_b(pp):
    ws = [w for w in pp.extract_words(x_tolerance=1.5, extra_attrs=["fontname"]) if "Bold" in w["fontname"]]
    out = []
    for yc, g in group_lines([(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in ws]):
        out.append((g[0][0], yc, " ".join(x[4] for x in g)))
    return out


def describe(title, hdr, key):
    parts = [f"{h.lower()} {v}" for h, v in key if v]
    return (title + ": " if title else "") + ", ".join(parts)


def main(pdf, outp, label, first_printed, pages):
    want = [int(x) for x in pages.split(",")]
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    seen, lines, diffs, held, conflicts = {}, [], [], [], []
    with pdfplumber.open(pdf) as pl:
        for pno in want:
            page, pp = doc[pno - 1], pl.pages[pno - 1]
            WA = [tuple(w[:5]) for w in page.get_text("words")]
            WB = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pp.extract_words(x_tolerance=1.5)]
            ta, ha = tables(WA, bold_lines_a(page))
            tb, hb = tables(WB, bold_lines_b(pp))
            ra = {(c, describe(t, h, k)) for t, h, rows in ta for c, k in rows.items()}
            rb = {(c, describe(t, h, k)) for t, h, rows in tb for c, k in rows.items()}
            if ra != rb:
                diffs.append({"page": pno, "only_a": sorted(ra - rb)[:5], "only_b": sorted(rb - ra)[:5]})
            held += [{"page": pno, "number": c, "why": y} for c, y in ha if (c, y) in hb]
            n = 0
            for t, h, rows in ta:
                for c, k in rows.items():
                    d = describe(t, h, k)
                    if (c, d) not in rb or not t:
                        continue
                    if c in seen:
                        if seen[c] != d:
                            conflicts.append({"page": pno, "number": c, "as_printed": d, "first": seen[c]})
                        continue
                    seen[c] = d; n += 1
                    lines.append(f"{pno}|{n}|{c}|{d.replace('|', '/')} ({label}, printed p{int(first_printed) + pno - 1})|0")
    res = {"doc": sha, "pages": doc.page_count, "agree": bool(lines) and not diffs, "diffs": diffs, "held": held,
           "conflicts": conflicts, "numbers": len(seen), "sections": {"0": label}, "rows": "\n".join(lines)}
    json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: res[k] for k in ("agree", "numbers", "diffs", "held", "conflicts")}, ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main(*sys.argv[1:6])
