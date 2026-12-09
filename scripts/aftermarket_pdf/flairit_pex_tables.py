"""Reader for the Flair-It PEX plumbing catalogue (Flair-It / PEXLock / Ecopoly / BestPEX; Michael's ChatGPT splits C093).

Tables (checked against page images): a 5.9 pt Gotham-Book header row containing DESCRIPTION, with number columns to its left
(BULK, BARCODED, BAGGED, ITEM, PART #) and pack columns to its right (BAG, CASE, QTY ...); cells in 7 pt Helvetica Neue;
a description may wrap onto a line without numbers; 7.6 pt Gotham-Bold headings name the table ("MANIFOLD VALVES").
Each number in a number column is one row: name = description + " (" + heading + "; " + column label + ")" - a bulk and a
barcoded number on the same line are two orderable items of the same product.

Pass A = pymupdf spans, pass B = pdfplumber words grouped into runs; both must give the same rows.
usage: python3 -I flairit_pex_tables.py <pdf> <out.json>"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUMCOL = {"BULK", "BARCODED", "BAGGED", "ITEM", "PART #", "PART#", "BOXED", "CARDED"}
NUM = re.compile(r"^\d{4,6}[A-Z]{0,3}$")
NUMX = re.compile(r"^(\d{4,6}[A-Z]{0,3})(?:\s+(\(\d+PK\)))?$")


def build(items, pno, width):
    """items: (kind, x0, y0, x1, text) kind in head (table header label), title (bold heading), cell.
    Header labels are not aligned with their cells, so a row is read by order: the leading number cells map to the
    table's number-column labels in order, the next cell starts the description, short all-digit cells right of the
    description are pack counts; lines without numbers continue the description when they start at its x."""
    hdr = [i for i in items if i[0] == "head"]
    titles = [i for i in items if i[0] == "title"]
    cells = [i for i in items if i[0] == "cell"]
    tables = []
    for d in [h for h in hdr if h[4].strip().upper() == "DESCRIPTION"]:
        line = sorted([h for h in hdr if abs(h[2] - d[2]) < 2.5], key=lambda h: h[1])
        i = line.index(d); run = [d]
        for j in range(i - 1, -1, -1):
            if line[j][4].strip().upper() in NUMCOL and run[0][1] - line[j][3] < 60: run.insert(0, line[j])
            else: break
        tables.append({"y": d[2], "x0": run[0][1] - 8, "numcols": [h[4].strip().upper() for h in run if h[4].strip().upper() in NUMCOL]})
    for t in tables:
        right = [u["x0"] for u in tables if u is not t and u["x0"] > t["x0"] + 40 and abs(u["y"] - t["y"]) < 400]
        t["x1"] = min(right + [width]) - 2
    out = []
    for t in tables:
        below = [u["y"] for u in tables if u is not t and u["y"] > t["y"] + 2 and u["x0"] < t["x1"] and u["x1"] > t["x0"]]
        below += [ti[2] for ti in titles if ti[2] > t["y"] + 2 and t["x0"] - 10 <= ti[1] < t["x1"]]
        yend = min(below + [10000]) - 1
        head = sorted([ti for ti in titles if ti[2] < t["y"] and t["x0"] - 10 <= ti[1] < t["x1"] and t["y"] - ti[2] < 60], key=lambda ti: ti[2])
        htxt = ""
        if head:
            last = head[-1]; grp = [h for h in head if abs(h[1] - last[1]) < 4 and last[2] - h[2] < 22]
            htxt = " ".join(h[4].strip() for h in grp)
        mine = sorted([c for c in cells if t["x0"] <= c[1] < t["x1"] and t["y"] + 2 < c[2] < yend], key=lambda c: (c[2], c[1]))
        lines = []
        for c in mine:
            if lines and abs(lines[-1][0][2] - c[2]) < 2.5: lines[-1].append(c)
            else: lines.append([c])
        lines = [sorted(l, key=lambda c: c[1]) for l in lines]
        k = 0
        while k < len(lines):
            l = lines[k]
            nums = []
            for c in l:
                m = NUMX.match(c[4].strip())
                if m and len(nums) < len(t["numcols"]) and (not nums or c[1] > nums[-1][0][1]):
                    nums.append((c, m.group(1), m.group(2) or ""))
                else:
                    break
            if not nums:
                k += 1; continue
            rest = l[len(nums):]
            desc_cells = [c for c in rest if not (re.fullmatch(r"\d{1,4}(?:/\d{1,4})?", c[4].strip()) and rest and c[1] > rest[0][1] + 60)]
            dx = desc_cells[0][1] if desc_cells else None
            parts = [c[4] for c in desc_cells]
            k += 1
            while k < len(lines) and dx is not None and not NUMX.match(lines[k][0][4].strip()) and abs(lines[k][0][1] - dx) < 6:
                parts += [c[4] for c in lines[k] if not re.fullmatch(r"\d{1,4}(?:/\d{1,4})?", c[4].strip())]
                k += 1
            desc = " ".join(" ".join(parts).split())
            bad = len(nums) != len(t["numcols"])
            for j, (c, num, note) in enumerate(nums):
                out.append({"page": pno + 1, "y": round(c[2]), "number": num, "col": (t["numcols"][j] if j < len(t["numcols"]) else "?").lower()
                            + (" " + note if note else ""), "desc": "" if bad else desc, "head": htxt})
    return out


def classify(font, size, text):
    if "Gotham-Book" in font and 5.5 <= size <= 6.3:
        return "head"
    if "Gotham-Bold" in font and 7.3 <= size <= 8.5:
        return "title"
    if "Helvetica" in font and 6.6 <= size <= 7.4:
        return "cell"
    return None


def pass_a(pdf):
    out = []
    for pno, p in enumerate(pymupdf.open(pdf)):
        items = []
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    t = s["text"].replace("\t", " ").strip()
                    k = classify(s["font"], s["size"], t)
                    if t and k == "head" and re.search(r"\S\s{3,}\S", t):
                        # one span holding several header labels ("BAGGED             DESCRIPTION"): split it,
                        # x of each label by its character offset
                        raw = s["text"]; x0, x1 = s["bbox"][0], s["bbox"][2]
                        for m in re.finditer(r"\S+(?: \S+)*", raw):
                            items.append((k, x0 + (x1 - x0) * m.start() / len(raw), s["bbox"][1], x0 + (x1 - x0) * m.end() / len(raw), m.group(0)))
                    elif t and k:
                        items.append((k, s["bbox"][0], s["bbox"][1], s["bbox"][2], t))
        out += build(items, pno, p.rect.width)
    return out


def pass_b(pdf):
    out = []
    with pdfplumber.open(pdf) as d:
        for pno, p in enumerate(d.pages):
            cx, cy = float(p.cropbox[0]), float(p.cropbox[1])
            runs = []
            for w in sorted(p.extract_words(extra_attrs=["fontname", "size"], x_tolerance=1.5), key=lambda w: (round(w["top"]), w["x0"])):
                f = w["fontname"].split("+")[-1]
                key = (f, round(w["size"], 1), round(w["top"]))
                if runs and runs[-1]["key"] == key and w["x0"] - runs[-1]["x1"] < 3.5:
                    runs[-1]["t"] += " " + w["text"]; runs[-1]["x1"] = w["x1"]
                else:
                    runs.append({"key": key, "x0": w["x0"], "top": w["top"], "x1": w["x1"], "t": w["text"]})
            items = []
            for r in runs:
                k = classify(r["key"][0], r["key"][1], r["t"])
                if k:
                    items.append((k, r["x0"] - cx, r["top"] - cy, r["x1"] - cx, r["t"]))
            out += build(items, pno, float(p.width))
    return out


def main(pdf, out):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    a, b = pass_a(pdf), pass_b(pdf)
    sq = lambda t: re.sub(r"\s+", "", t)
    key = lambda r: (r["page"], r["number"], r["col"], sq(r["desc"]), sq(r["head"]))
    ka, kb = sorted(map(key, a)), sorted(map(key, b))
    by = {}
    for r in a:
        by.setdefault(r["number"], []).append(r)
    rows, held, secs = [], [], {}
    for num, rs in by.items():
        names = {r["desc"] for r in rs if r["desc"]} or {""}
        if len(names) > 1:
            held.append({"number": num, "reason": "number printed with two descriptions", "text": " | ".join(sorted(names))}); continue
        r = next((x for x in rs if x["desc"]), rs[0])
        if not r["desc"]:
            held.append({"number": num, "reason": "no description", "page": r["page"]}); continue
        if not re.fullmatch(r"\d{5}", num):
            held.append({"number": num, "reason": "not the 5-digit shape every other number has (possible dropped leading zero)", "page": r["page"]}); continue
        heads = sorted({x["head"] for x in rs if x["head"]})
        name = r["desc"] + " (" + "; ".join(heads + [r["col"]]) + ")"
        secs.setdefault(heads[0] if heads else "", format(len(secs), "x"))
        rows.append((r["page"], r["y"], num, name.replace("|", "/"), secs[heads[0] if heads else ""]))
    rows.sort()
    lines = [f"{p}|{n}|{num}|{name}|{s}" for n, (p, _, num, name, s) in enumerate(rows, 1)]
    res = {"doc": sha, "pages": pymupdf.open(pdf).page_count, "agree": ka == kb, "pass_a": len(a), "pass_b": len(b),
           "only_a": sorted(set(ka) - set(kb))[:10], "only_b": sorted(set(kb) - set(ka))[:10],
           "sections": {v: k for k, v in secs.items()}, "rows": "\n".join(lines), "held": held}
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({"pass_a": len(a), "pass_b": len(b), "agree": ka == kb, "only_a": len(set(ka) - set(kb)),
                      "only_b": len(set(kb) - set(ka)), "rows": len(lines), "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:3])
