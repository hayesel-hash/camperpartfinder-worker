"""Reader for Knott-Avonride Ltd (UK) "Trailer Components & Accessories" KF032D, January 2018 (44 pp, InDesign, text layer).

Two layouts are read; every other page (coupling assemblies, cables, studs, jockey wheels, propstands, mudguards, drawbars,
lamps ...) is left for a later extension and reported as "not read".

Layout 1 - "Description | To Suit | Part Number" tables (coupling spares pp 4-6, auto-reverse brake parts p13; checked against
page images): a Description cell (with its callout number) spans several rows; each row has a To Suit cell and a Part Number cell
(a small note such as "(old)", "(current as shown)", "(qty. 2)" may follow the number).  Columns come from the header words; a
Description cell is bounded by the horizontal rules that cross the Description column (plus the header and the table end), a
row by the rules that cross the Part Number column.
Layout 2 - "Drums & Hubs" matrices (pp 15-16): columns Brake Size / Type | Casting Number | Description | Kit Prefix | Bearing |
Bearing Kit Inc. Seal | Grease Cap | Hub Nut.  Only the last three columns are Knott part numbers (casting numbers, kit
prefixes such as 5201xx / C24001 and the ISO / NTN bearing numbers are not); the name is the column header plus the size /
thread printed under the number ("Grease Cap (48mm)", "Hub Nut (M20)").

A number printed with two different names (descriptions, or notes in layout 2) is held, never merged.  "To Suit" values are
fitment and are kept only as text in the name ("- to suit 200x50; 203x40").

Pass A = pymupdf words + drawings, pass B = pdfplumber words + lines / rects; rows are compared and must agree.
Rows in the supplied-lane format page|n|number|description|section.

usage: python3 -I knott_avonride_kf032d.py <pdf> <out.json>"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^(?=(?:\D*\d){4})(?:\d{5,10}|\d{5}-\d|[0-9][0-9A-Z]\d{4}\.\d{3}|\d{6}PL)$")
INT = re.compile(r"^\d{1,2}$")


LAYOUT1_PAGES = {8, 9, 10, 18, 20, 24, 29}   # pdf pages checked against page images (printed 4-6, 12, 13, 17, 22)
LAYOUT2_PAGES = {22, 23}                      # printed 15-16 Drums & Hubs


def sq(t):
    # a word broken at a soft hyphen ("cur\xad rent" in pymupdf, "cur- rent" in pdfplumber) is joined
    t = re.sub(r"(\w)[\xad-] (\w)", r"\1\2", " ".join(t.split()))
    return t.replace("\xad", "")


def reading_order(ws):
    """cluster words into lines (top within 2.5 pt of the line's first word), then left to right"""
    lines = []
    for w in sorted(ws, key=lambda w: (w[1], w[0])):
        if lines and abs(w[1] - lines[-1][0][1]) < 2.5:
            lines[-1].append(w)
        else:
            lines.append([w])
    return [w for l in lines for w in sorted(l, key=lambda w: w[0])]


def line_words(words, y, tol=2.5):
    return sorted([w for w in words if abs(w[1] - y) < tol], key=lambda w: w[0])


def text_in(words, x0, x1, y0, y1):
    ws = reading_order([w for w in words if x0 <= w[0] < x1 and y0 <= (w[1] + w[3]) / 2 < y1])
    return sq(" ".join(w[4] for w in ws))


def footer_y(words, H):
    f = [w[1] for w in words if "knottuk.com" in w[4] and w[1] > H * 0.8]
    return min(f) if f else H - 30


def layout1(words, segs, pno, H):
    """words: (x0, y0, x1, y1, text); segs: horizontal rules (y, x0, x1)."""
    heads = []
    for w in words:
        if w[4] != "Description":
            continue
        L = line_words(words, w[1])
        right = [v for v in L if v[0] > w[0]]
        part = [v for v in right if v[4] == "Part" and any(u[4] == "Number" and 0 < u[0] - v[2] < 8 for u in L)]
        if not part:
            continue
        part = min(part, key=lambda v: v[0])
        # the next table's Description on the same line closes this table on the right
        nxt = [v[0] for v in right if v[4] == "Description" and v[0] > part[0]]
        suit = [v for v in right if v[4] == "To" and v[0] < part[0]]
        heads.append({"x": w[0], "y0": w[1], "y1": w[3], "part": part[0], "suit": suit[0][0] if suit else None,
                      "right": (min(nxt) - 15) if nxt else 10_000})
    fy = footer_y(words, H)
    rows = []
    for h in heads:
        below = [g["y0"] for g in heads if g["y0"] > h["y1"] + 2 and g["x"] < h["right"] and g["right"] > h["x"]]
        bot = min(below + [fy]) - 1
        dx0, dx1 = h["x"] - 18, (h["suit"] if h["suit"] else h["part"]) - 2
        txt0 = h["x"] + 12          # inside the description text (right of any callout number)
        gl = sorted({round(s[0], 1) for s in segs if h["y1"] < s[0] < bot and s[1] < txt0 + 6 and s[2] > txt0 + 20})
        gb = [h["y1"]] + gl + [bot]
        nx0, nx1 = h["part"] - 3, h["right"]
        rl = sorted({round(s[0], 1) for s in segs if h["y1"] < s[0] < bot and s[1] < h["part"] + 4 and s[2] > h["part"] + 30})
        rb = [h["y1"]] + rl + [bot]
        # a To Suit cell may span several Part Number rows: its own rules are those crossing the To Suit column
        sl = sorted({round(s[0], 1) for s in segs if h["suit"] and h["y1"] < s[0] < bot and s[1] < h["suit"] + 4 and s[2] > h["suit"] + 25})
        sb = [h["y1"]] + sl + [bot]
        cells = [w for w in words if nx0 <= w[0] < nx1 and h["y1"] < (w[1] + w[3]) / 2 < bot]
        for w in cells:
            if not NUM.match(w[4]):
                continue
            yc = (w[1] + w[3]) / 2
            g0 = max(b for b in gb if b <= yc); g1 = min(b for b in gb if b > yc)
            r0 = max(b for b in rb if b <= yc); r1 = min(b for b in rb if b > yc)
            s0 = max(b for b in sb if b <= yc); s1 = min(b for b in sb if b > yc)
            # the description words that are not callout integers; keep "2 x Fixed Shoes" style counts
            desc = text_in_keep_counts(words, dx0, dx1, g0, g1)
            suit = text_in(words, h["suit"] - 3, h["part"] - 3, s0, s1) if h["suit"] else ""
            note = " ".join(v[4] for v in sorted([v for v in cells if v is not w and r0 <= (v[1] + v[3]) / 2 < r1],
                                                 key=lambda v: (round(v[1] / 3), v[0])))
            rows.append({"page": pno + 1, "y": round(w[1]), "number": w[4], "desc": desc, "suit": suit, "note": sq(note),
                         "layout": 1})
    return rows


def text_in_keep_counts(words, x0, x1, y0, y1):
    ws = reading_order([w for w in words if x0 <= w[0] < x1 and y0 <= (w[1] + w[3]) / 2 < y1])
    # a callout number sits in its own sub-column left of the description text; integers inside the text
    # ("2 x Fixed Shoes", "220 x 100 x 90", "Knott 55 Centres") are kept
    left = min([w[0] for w in ws if not INT.match(w[4])] + [10_000])
    return sq(" ".join(w[4] for w in ws if not (INT.match(w[4]) and w[0] < left - 3)))


def layout2(words, pno, H):
    rows = []
    fy = footer_y(words, H)
    hubs = [w for w in words if w[4] == "Hub" and any(v[4] == "Nut" and abs(v[1] - w[1]) < 2.5 and 0 < v[0] - w[2] < 8 for v in words)]
    hubs.sort(key=lambda w: w[1])
    for k, hub in enumerate(hubs):
        L = [w for w in words if abs(w[1] - hub[1]) < 14]
        grease = [w for w in L if w[4] == "Grease" and w[0] < hub[0]]
        # "Bearing / Kit Inc. / Seal" (Kit under Bearing) or "Bearing Kit / Inc. Seal" (Kit right of Bearing)
        kits = []
        for w in L:
            if w[4] != "Kit" or w[0] >= hub[0]:
                continue
            b = [v for v in L if v[4] == "Bearing" and ((abs(v[0] - w[0]) < 3 and v[1] < w[1]) or (abs(v[1] - w[1]) < 2.5 and 0 < w[0] - v[2] < 8))]
            if b:
                kits.append(min(b, key=lambda v: v[0]))
        if not grease or not kits:
            continue
        grease = max(grease, key=lambda w: w[0]); kit = max(kits, key=lambda w: w[0])
        hy1 = max(w[3] for w in L if w[0] >= kit[0] - 3)
        bot = min([h[1] - 14 for h in hubs[k + 1:]] + [fy]) - 1
        cols = [(kit[0] - 3, grease[0] - 3, "Bearing Kit Inc. Seal"), (grease[0] - 3, hub[0] - 3, "Grease Cap"),
                (hub[0] - 3, hub[0] + 60, "Hub Nut")]
        for x0, x1, name in cols:
            cells = sorted([w for w in words if x0 <= w[0] < x1 and hy1 < (w[1] + w[3]) / 2 < bot], key=lambda w: (w[1], w[0]))
            for w in cells:
                if not NUM.match(w[4]):
                    continue
                # the size / thread note: "(...)" words on this line or the next line of the same cell
                nums_below = [v[1] for v in cells if NUM.match(v[4]) and v[1] > w[1] + 2]
                lim = min(nums_below + [w[3] + 12])
                note = sq(" ".join(v[4] for v in cells if v is not w and not NUM.match(v[4]) and w[1] - 2 <= v[1] < lim))
                rows.append({"page": pno + 1, "y": round(w[1]), "number": w[4], "desc": name, "suit": "", "note": note,
                             "layout": 2})
    return rows


def segs_pymupdf(page):
    out = []
    for dr in page.get_drawings():
        for it in dr["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                if abs(a.y - b.y) < 0.6 and abs(a.x - b.x) > 5:
                    out.append(((a.y + b.y) / 2, min(a.x, b.x), max(a.x, b.x)))
            elif it[0] == "re":
                r = it[1]
                if r.height < 1.5 and r.width > 5:
                    out.append(((r.y0 + r.y1) / 2, r.x0, r.x1))
                elif r.width > 5 and r.height >= 1.5:
                    out.append((r.y0, r.x0, r.x1)); out.append((r.y1, r.x0, r.x1))
    return out


def pass_a(pdf):
    out = []
    for pno, p in enumerate(pymupdf.open(pdf)):
        words = [(w[0], w[1], w[2], w[3], w[4]) for w in p.get_text("words")]
        segs = segs_pymupdf(p)
        if pno + 1 in LAYOUT1_PAGES:
            out += layout1(words, segs, pno, p.rect.height)
        if pno + 1 in LAYOUT2_PAGES:
            out += layout2(words, pno, p.rect.height)
    return out


def pass_b(pdf):
    out = []
    with pdfplumber.open(pdf) as d:
        for pno, p in enumerate(d.pages):
            words = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in p.extract_words(x_tolerance=1.5, y_tolerance=2)]
            segs = []
            for l in p.lines:
                if abs(l["top"] - l["bottom"]) < 0.6 and l["x1"] - l["x0"] > 5:
                    segs.append(((l["top"] + l["bottom"]) / 2, l["x0"], l["x1"]))
            for r in p.rects:
                if r["height"] < 1.5 and r["width"] > 5:
                    segs.append(((r["top"] + r["bottom"]) / 2, r["x0"], r["x1"]))
                elif r["width"] > 5:
                    segs.append((r["top"], r["x0"], r["x1"])); segs.append((r["bottom"], r["x0"], r["x1"]))
            if pno + 1 in LAYOUT1_PAGES:
                out += layout1(words, segs, pno, float(p.height))
            if pno + 1 in LAYOUT2_PAGES:
                out += layout2(words, pno, float(p.height))
    return out


def main(pdf, out):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    a, b = pass_a(pdf), pass_b(pdf)
    S = lambda t: re.sub(r"\s+", "", t)
    key = lambda r: (r["page"], r["number"], S(r["desc"]), S(r["suit"]), S(r["note"]))
    ka, kb = sorted(map(key, a)), sorted(map(key, b))
    by = {}
    for r in sorted(a, key=lambda r: (r["page"], r["y"])):
        by.setdefault(r["number"], []).append(r)
    rows, held = [], []
    for num, rs in by.items():
        if rs[0]["layout"] == 2:
            names = {r["desc"] + (" " + r["note"] if r["note"] else "") for r in rs}
        else:
            names = {r["desc"] for r in rs}
        P = lambda t: " ".join(re.sub(r"s$", "", x) for x in t.lower().split())   # "Bellow" = "Bellows"
        if len({P(n) for n in names}) > 1 or any(r["layout"] != rs[0]["layout"] for r in rs):
            held.append({"number": num, "reason": "number printed with two names", "pages": sorted({r["page"] for r in rs}),
                         "text": " | ".join(sorted(names))}); continue
        name = rs[0]["desc"] + (" " + rs[0]["note"] if rs[0]["layout"] == 2 and rs[0]["note"] else "")
        if not rs[0]["desc"]:
            held.append({"number": num, "reason": "no description found", "page": rs[0]["page"]}); continue
        if rs[0]["layout"] == 1:
            notes = []
            for r in rs:
                if r["note"] and r["note"] not in notes:
                    notes.append(r["note"])
            suits = []
            for r in rs:
                if r["suit"] and r["suit"].lower() not in [x.lower() for x in suits]:
                    suits.append(r["suit"])
            if notes:
                name += " " + " ".join(notes)
            if suits:
                name += " - to suit " + "; ".join(suits)
        rows.append((rs[0]["page"], rs[0]["y"], num, sq(name).replace("|", "/")))
    # one-transposition look-alikes of another number with the same description in this document (567002 / 576002) are held
    def swap1(a, b):
        d = [i for i in range(len(a)) if a[i] != b[i]] if len(a) == len(b) else []
        return len(d) == 2 and d[1] == d[0] + 1 and a[d[0]] == b[d[1]] and a[d[1]] == b[d[0]]
    keep = []
    for row in rows:
        twins = [o for o in rows if o is not row and swap1(row[2], o[2]) and o[3].split(" ")[0] == row[3].split(" ")[0]]
        # the misprint is the one whose 3-character prefix is rarer among this document's numbers (567002 vs the 576xxx dampers)
        pre = lambda n: sum(1 for o in rows if o[2][:3] == n[:3])
        if twins and pre(row[2]) < min(pre(o[2]) for o in twins):
            held.append({"number": row[2], "reason": "one transposition from " + twins[0][2] + " with the same description",
                         "page": row[0], "text": row[3]}); continue
        keep.append(row)
    rows = keep
    rows.sort()
    lines = [f"{p}|{n}|{num}|{name}|0" for n, (p, _, num, name) in enumerate(rows, 1)]
    res = {"doc": sha, "pages": pymupdf.open(pdf).page_count, "agree": ka == kb, "pass_a": len(a), "pass_b": len(b),
           "only_a": sorted(set(ka) - set(kb))[:20], "only_b": sorted(set(kb) - set(ka))[:20],
           "pages_read": sorted({r["page"] for r in a}),
           "sections": {"0": "Knott-Avonride Trailer Components & Accessories KF032D (Jan 2018)"}, "rows": "\n".join(lines),
           "held": held}
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({"pass_a": len(a), "pass_b": len(b), "agree": ka == kb, "only_a": len(set(ka) - set(kb)),
                      "only_b": len(set(kb) - set(ka)), "rows": len(lines), "held": len(held), "pages": res["pages_read"]}))


if __name__ == "__main__":
    main(*sys.argv[1:3])
