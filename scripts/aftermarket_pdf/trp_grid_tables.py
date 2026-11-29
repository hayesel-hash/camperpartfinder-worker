"""TRP International 2026 Trailer Parts Catalogue ("trp axle, suspension & frame components", InDesign, two-up spreads
stored as rotated pages): spec tables whose first column is PART #, drawn as a full cell grid (thin grey strokes), e.g.

    DOUBLE LIP GREASE SEALS                                   <- orange 13 pt title
    PART #    | PACKAGED PARTS KIT# | AXLE CAPACITY | SHAFT DIAM. | ... | SPINDLE | REF. # | BOX QTY. | BOX WT.
    GS-1250DL | PP-GSK-1            | 2,000 lb.     | 1.250"      | ... | BT8     | 12192TB| 1,680 pc.| 50 lb.

Rows and columns come from the drawn grid: every body cell has its own vertical strokes, so the distinct y-ranges of the
vertical strokes under a header are the rows and their x positions are the column edges. The header row is the band
between the title and the first body row; header words are joined per column (stacked labels "AXLE" / "CAPACITY").

Name = "<title>: <DESCRIPTION cell>; <label>: <value>; ..." (no DESCRIPTION column: "<title>; <label>: <value>; ...").
Left out of the name: REF # / REFERENCE # columns (other numbers printed without a brand - kept out until Larry decides
whether they count as a cross-reference), PACKAGED PARTS KIT# (TRP's packaged-version number), BOX QTY. / BOX WT.
(packaging), SPINDLE / FITS columns (fitment), and N/A cells.

Held: a PART # cell that is not exactly one TRP-style number, a table without a title, a number printed with two names.

Pass A: pymupdf words / spans / drawings (rotation matrix applied). Pass B: pdfplumber words / chars / edges (pdfplumber
applies the page rotation itself). Rows are kept only when both passes give the same (page, number, name).

usage: python3 -I trp_grid_tables.py <pdf> <out.json>
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

SIZE_B = 1.0  # pdfplumber / pymupdf font size ratio for this file (checked: equal)
NUM = re.compile(r"^(?=[A-Z0-9./-]*\d)[A-Z0-9][A-Z0-9./-]{1,39}$")
DROP = re.compile(r"\bREF\b|REFERENCE|PACKAGED|^BOX|SPINDLE|^FITS?\b|QTY|QUANTITY|^CASE|^SKID|^PALLET|^CRATE", re.I)
# group labels over several columns ("DIMENSIONS" over A | B | C, "DESCRIPTION" over AXLE CAP. | BOLT DIA. ...) are not
# always placed over the same column by the two passes, so a leading group word is removed from every label
GROUP = re.compile(r"^(?:DIMENSIONS|DESCRIPTION)\s+(?=\S)")
NA = {"N/A", "NA", "-", ""}
PAIR = re.compile(r"-\d+[A-Z]*/\d+[A-Z]*$")
KIT = re.compile(r"^(\S+)\s+\((Complete Kit)\)$")
# rows whose name names another maker or carries an unbranded reference number ("DX# 008-288-03") are held: wording
# decision pending with Larry (as for the Kodiak bracket rows)
OTHER = re.compile(r"AL-?KO|Rockwell|Dexter|Lippert|Kodiak|\bLCI\b|\bUFP\b|Hayes|Warner|DX#|REF\s*#", re.I)


def _cluster(vals, tol=0.8):
    out = []
    for v in sorted(vals):
        if out and v - out[-1][-1] <= tol:
            out[-1].append(v)
        else:
            out.append([v])
    return [sum(c) / len(c) for c in out]


def build_tables(words, vsegs, hsegs, titles, header_hits, fills):
    """words: (x0, y0, x1, y1, text); vsegs: (x, y0, y1); hsegs: (y, x0, x1); titles: (x0, y0, x1, y1, text);
    header_hits: (x0, y0, x1, y1) of each 'PART' word followed by '#'."""
    tables = []
    for hx0, hy0, hx1, hy1 in header_hits:
        x_left = hx0 - 8
        # first body row: vertical strokes starting just below the header word
        below = [s for s in vsegs if -1 <= s[1] - hy1 < 25 and hx0 < s[0] < hx0 + 200]
        if not below:
            continue
        top = min(s[1] for s in below)
        y1_first = max(s[2] for s in below if abs(s[1] - top) < 1.2)
        # right edge: the horizontal rule at the bottom of the first row, followed piece by piece from the left edge
        x_right = None
        for yb in (y1_first, top):
            pieces = sorted([h for h in hsegs if abs(h[0] - yb) < 1.0], key=lambda h: h[1])
            start = [h for h in pieces if hx0 - 14 < h[1] < hx0 + 2]
            if not start:
                continue
            end = max(h[2] for h in start)
            for h in pieces:
                if h[1] > end + 1.5:
                    break
                end = max(end, h[2])
            x_right = end + 0.5
            break
        if x_right is None:
            continue
        inside = [s for s in vsegs if x_left < s[0] < x_right - 1.0]
        row_ranges = []
        y = top
        while True:
            segs = [s for s in inside if abs(s[1] - y) < 1.2]
            if not segs:
                break
            y1 = max(s[2] for s in segs)
            row_ranges.append((y, y1, [s[0] for s in segs]))
            nxt = [s[1] for s in inside if y1 - 0.2 < s[1] < y1 + 2.5]
            if not nxt:
                break
            y = min(nxt)
        edges = _cluster([x for r in row_ranges for x in r[2]])
        if not edges:
            continue
        # header band = the filled header cell around the PART label
        cx, cy = (hx0 + hx1) / 2, (hy0 + hy1) / 2
        cells = [f for f in fills if f[0] <= cx <= f[2] and f[1] <= cy <= f[3] and f[3] - f[1] < 45]
        if not cells:
            continue
        band_top = min(f[1] for f in cells) - 0.5
        hwords = [w for w in words if band_top < (w[1] + w[3]) / 2 < top - 0.3 and x_left < (w[0] + w[2]) / 2 < x_right]
        if not hwords:
            continue
        bounds = [x_left] + edges + [x_right]

        def col_of(x):
            for i in range(len(bounds) - 1):
                if bounds[i] <= x < bounds[i + 1]:
                    return i
            return None

        # group labels ("DIMENSIONS" over "A | B | C"): an upper-line word with lower-line words beneath it in >= 2
        # columns that have no upper-line word of their own is prefixed to each of those columns' labels
        mid = (min(w[1] for w in hwords) + max(w[3] for w in hwords)) / 2
        upper = [w for w in hwords if (w[1] + w[3]) / 2 < mid - 2]
        lower = [w for w in hwords if (w[1] + w[3]) / 2 > mid + 2]
        cols_upper = {col_of((w[0] + w[2]) / 2) for w in upper}
        cols_lower = {col_of((w[0] + w[2]) / 2) for w in lower}
        group_of, skip = {}, set()
        for w in upper:
            own = col_of((w[0] + w[2]) / 2)
            if own is None or own not in cols_lower:
                continue
            others = [v for v in upper if v is not w and col_of((v[0] + v[2]) / 2) == own]
            spanned = {own}
            for step in (-1, 1):
                c = own + step
                while c in cols_lower and c not in cols_upper and 0 < c < len(bounds) - 1:
                    spanned.add(c)
                    c += step
            xa, xb = bounds[min(spanned)], bounds[max(spanned) + 1]
            centred = abs((w[0] + w[2]) / 2 - (xa + xb) / 2) < 0.15 * (xb - xa)
            if len(spanned) >= 2 and not others and centred:
                for c in spanned:
                    group_of[c] = "" if w[4].upper() == "DESCRIPTION" else w[4]
                skip.add(id(w))
        labels = {}
        for w in sorted(hwords, key=lambda w: (round(w[1]), w[0])):
            if id(w) in skip:
                continue
            c = col_of((w[0] + w[2]) / 2)
            if c is not None:
                labels.setdefault(c, []).append(w[4])
        labels = {c: ((group_of[c] + " ") if group_of.get(c) else "") + " ".join(v) for c, v in labels.items()}
        if not labels.get(0, "").upper().startswith("PART"):
            continue
        # title = section heading (>= 20 pt, same page column, nearest above; stacked lines joined) + " - " +
        # subtitle (orange 12-20 pt line between the heading and the header band)
        above = [t for t in titles if t[3] <= band_top + 1 and abs(t[0] - x_left) < 30]
        heads = [t for t in above if t[5] >= 20]
        subs = [t for t in above if t[5] < 20]
        title_bits = []
        hy = None
        if heads:
            last = max(heads, key=lambda t: t[3])
            group = [last]
            while True:
                prev = [t for t in heads if group[0][1] - 32 < t[3] <= group[0][1] + 6 and t[3] < group[0][3] - 4
                        and abs(t[0] - group[0][0]) < 5 and t not in group]
                if not prev:
                    break
                group.insert(0, max(prev, key=lambda t: t[3]))
            hy = last[3]
            title_bits.append(" ".join(t[4] for t in group))
        sub = [t for t in subs if (hy is None or t[1] >= hy - 1) and band_top - t[3] < 140]
        if sub:
            best = max(sub, key=lambda t: t[3])
            line = " ".join(t[4] for t in sorted([t for t in sub if abs(t[3] - best[3]) < 2], key=lambda t: t[0]))
            # a subtitle printed over two lines ("HOT FORGED" / "INTEGRATED FLANGE") is joined
            up = [t for t in sub if best[1] - 6 < t[3] < best[3] - 4 and abs(t[0] - best[0]) < 3]
            if up:
                line = max(up, key=lambda t: t[3])[4] + " " + line
            title_bits.append(line)
        title = " - ".join(title_bits) if title_bits else None
        rows = []
        for y0, y1, _ in row_ranges:
            cells = {}
            for w in sorted(words, key=lambda w: (round((w[1] + w[3]) / 2), w[0])):
                cy = (w[1] + w[3]) / 2
                if y0 < cy < y1 and x_left < (w[0] + w[2]) / 2 < x_right:
                    c = col_of((w[0] + w[2]) / 2)
                    cells.setdefault(c, []).append(w)
            joined = {}
            for c, ws in cells.items():
                ws = sorted(ws, key=lambda w: (round(w[1] / 2.5), w[0]))
                joined[c] = " ".join(w[4] for w in ws)
            rows.append(joined)
        tables.append({"title": title, "labels": labels, "rows": rows, "ncols": len(bounds) - 1})
    return tables


def name_rows(tables, page):
    out, held = [], []
    for t in tables:
        lab = t["labels"]
        desc_col = next((c for c, l in lab.items() if l.upper() == "DESCRIPTION"), None)
        for r in t["rows"]:
            num = r.get(0, "").strip()
            note = None
            mk = KIT.match(num)
            if mk:
                num, note = mk.group(1), mk.group(2)
            if not t["title"]:
                held.append({"page": page, "cell": num, "why": "table without a title"})
                continue
            if PAIR.search(num):
                held.append({"page": page, "cell": num, "why": "LH/RH pair shorthand (two numbers in one cell)"})
                continue
            if not NUM.match(num):
                if num and num.upper() not in NA:
                    held.append({"page": page, "cell": num, "why": "PART # cell is not one number"})
                continue
            bits = []
            for c in sorted(r):
                if c == 0 or c == desc_col:
                    continue
                l = GROUP.sub("", lab.get(c, ""))
                v = r[c].strip()
                if not l or DROP.search(l) or v.upper() in NA:
                    continue
                bits.append(f"{l}: {v}")
            title = t["title"].strip()
            if note:
                title = f"{title} [{note}]"
            if desc_col is not None and r.get(desc_col, "").strip() not in NA:
                name = f"{title}: {r[desc_col].strip()}"
            else:
                name = title
            if bits:
                name += "; " + "; ".join(bits)
            name = re.sub(r"\s+", " ", name)
            if OTHER.search(name):
                held.append({"page": page, "cell": num, "why": "name carries another maker's name or number",
                             "name": name})
                continue
            out.append({"page": page, "number": num, "description": name})
    return out, held


def pass_a(path):
    doc = pymupdf.open(path)
    rows, held = [], []
    for i, p in enumerate(doc):
        m = p.rotation_matrix
        words = []
        for w in p.get_text("words"):
            r = pymupdf.Rect(w[:4]) * m
            words.append((r.x0, r.y0, r.x1, r.y1, w[4]))
        vsegs, hsegs, fills = [], [], []
        for d in p.get_drawings():
            if d.get("fill") is not None and "f" in d.get("type", ""):
                r = d["rect"] * m
                fills.append((r.x0, r.y0, r.x1, r.y1))
            if d.get("type") != "s" or (d.get("width") or 0) > 1.0:
                continue
            for it in d["items"]:
                if it[0] != "l":
                    continue
                a, b = it[1] * m, it[2] * m
                if abs(a.x - b.x) < 0.3 and abs(a.y - b.y) > 5:
                    vsegs.append((a.x, min(a.y, b.y), max(a.y, b.y)))
                elif abs(a.y - b.y) < 0.3 and abs(a.x - b.x) > 5:
                    hsegs.append((a.y, min(a.x, b.x), max(a.x, b.x)))
        titles = []
        for b in p.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                for s in ln["spans"]:
                    if s["size"] > 12 and "CondensedB" in s["font"] and s["text"].strip() and s["text"].strip() != "NEW":
                        r = pymupdf.Rect(s["bbox"]) * m
                        titles.append((r.x0, r.y0, r.x1, r.y1, s["text"].strip(), s["size"]))
        hits = []
        for w in words:
            if w[4] == "PART":
                if any(abs(v[1] - w[1]) < 2 and 0 <= v[0] - w[2] < 8 and v[4].startswith("#") for v in words):
                    hits.append(w[:4])
            elif w[4] == "PART#":
                hits.append(w[:4])
        r, h = name_rows(build_tables(words, vsegs, hsegs, titles, hits, fills), i + 1)
        rows += r
        held += h
    return rows, held


def pass_b(path):
    rows, held = [], []
    with pdfplumber.open(path) as pdf:
        for i, p in enumerate(pdf.pages):
            words = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in
                     p.extract_words(keep_blank_chars=False, use_text_flow=False, extra_attrs=[])]
            vsegs, hsegs = [], []
            for e in p.edges:
                if (e.get("linewidth") or 0) > 1.0:
                    continue
                if e.get("orientation") == "v" and e["bottom"] - e["top"] > 5:
                    vsegs.append((e["x0"], e["top"], e["bottom"]))
                elif e.get("orientation") == "h" and e["x1"] - e["x0"] > 5:
                    hsegs.append((e["top"], e["x0"], e["x1"]))
            titles = []
            tw = p.extract_words(extra_attrs=["fontname", "size"])
            big = [w for w in tw if w["size"] > 12 and "CondensedB" in w["fontname"] and w["text"] != "NEW"]
            lines = []
            for w in sorted(big, key=lambda w: (round(w["bottom"]), w["x0"])):
                if lines and abs(lines[-1][-1]["bottom"] - w["bottom"]) < 1.5 and 0 <= w["x0"] - lines[-1][-1]["x1"] < 15 \
                        and abs(lines[-1][-1]["size"] - w["size"]) < 0.5:
                    lines[-1].append(w)
                else:
                    lines.append([w])
            for ln in lines:
                titles.append((ln[0]["x0"], min(w["top"] for w in ln), ln[-1]["x1"], max(w["bottom"] for w in ln),
                               " ".join(w["text"] for w in ln), ln[0]["size"] / SIZE_B))
            fills = [(r["x0"], r["top"], r["x1"], r["bottom"]) for r in p.rects if r.get("fill")]
            hits = []
            for w in words:
                if w[4] == "PART":
                    if any(abs(v[1] - w[1]) < 2 and 0 <= v[0] - w[2] < 8 and v[4].startswith("#") for v in words):
                        hits.append(w[:4])
                elif w[4] == "PART#":
                    hits.append(w[:4])
            r, h = name_rows(build_tables(words, vsegs, hsegs, titles, hits, fills), i + 1)
            rows += r
            held += h
    return rows, held


def main(path, out):
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    a, ha = pass_a(path)
    b, hb = pass_b(path)
    ka = {(r["page"], r["number"], r["description"]) for r in a}
    kb = {(r["page"], r["number"], r["description"]) for r in b}
    agreed = ka & kb
    disagreed = sorted((ka ^ kb))
    names = {}
    for pg, num, desc in sorted(agreed):
        names.setdefault(num, set()).add(desc)
    rows, held = [], list(ha)
    for pg, num, desc in sorted(agreed):
        if len(names[num]) > 1:
            held.append({"page": pg, "cell": num, "why": "number printed with two names", "names": sorted(names[num])})
            continue
        if any(r["number"] == num for r in rows):
            continue
        rows.append({"page": pg, "number": num, "description": desc})
    json.dump({"doc": sha, "pages": len(pymupdf.open(path)), "rows": rows, "held": held,
               "disagreed": [list(d) for d in disagreed]}, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({"rows": len(rows), "held": len(held), "disagreed": len(disagreed), "a": len(ka), "b": len(kb)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
