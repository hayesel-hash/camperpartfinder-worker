"""Reader for the Optronics "Vehicular Lighting Products" catalogue 2011 (Optronics International, Muskogee OK; 32 pp).

Layout (checked against page images): product blocks under 14 pt CenturyGothic-Bold headings ("Utility Trailer Lights for /
Under 80" Wide Trailers"); each item line starts with the Optronics number in 11 pt CenturyGothic-Bold (blue), followed by a
10 pt FranklinGothic-Book description to its right, wrapping onto further lines in the same column.  Item groups can sit in
up to three columns.  9 pt italic packaging notes ("Clam", "Slipover blister on all") are not part of the description.
The last two pages are an index "NUMBER ......... page" - used as pass C (every number and its printed page must match).

Pass A = pymupdf spans, pass B = pdfplumber words (font / size / colour), both rebuilding (number, pdf page, description,
heading); compared with whitespace removed (pdfplumber splits words at the fl / fi ligatures).  A number printed with two different descriptions is held; marine-only items (docking / deck flood lights, marine
outlets) are held as out of scope.  Name = description + " (" + heading + ")".
Rows are written in the supplied-lane format page|n|number|description|section.

usage: python3 -I optronics_catalog_blocks.py <pdf> <out.json>"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^[A-Z]{1,4}\d{1,4}[A-Z]{0,5}$")
IDX = re.compile(r"^([A-Z]{1,4}\d{1,4}[A-Z]{0,5})\s*\.{2,}\s*(\d{1,2})$")
OFFSET = 2  # printed page = pdf page - 2
MARINE = re.compile(r"(?i)\bmarine\b|\bdocking\b|\bdeck (?:mount )?flood")


def clean(t):
    t = t.replace("ﬂ ", "fl").replace("ﬁ ", "fi").replace("ﬂ", "fl").replace("ﬁ", "fi")
    return " ".join(t.replace("|", "/").split())


def build(page_items, pno, width):
    """page_items: list of (kind, x0, y0, text) with kind in num / desc / head."""
    nums = sorted([i for i in page_items if i[0] == "num"], key=lambda i: (i[1], i[2]))
    heads = sorted([i for i in page_items if i[0] == "head"], key=lambda i: (round(i[1] / 6), i[2]))
    descs = [i for i in page_items if i[0] == "desc"]
    # merge consecutive heading lines (same x, < 20 pt apart)
    hblocks = []
    for h in heads:
        if hblocks and abs(hblocks[-1]["x"] - h[1]) < 6 and 0 < h[2] - hblocks[-1]["y_last"] < 20:
            hblocks[-1]["text"] += " " + h[3]
            hblocks[-1]["y_last"] = h[2]
        else:
            hblocks.append({"x": h[1], "y": h[2], "y_last": h[2], "text": h[3]})
    colx = sorted({round(n[1] / 10) * 10 for n in nums})
    right_heads = any(h["x"] >= 280 for h in hblocks)
    rows = []
    for n in nums:
        cx = round(n[1] / 10) * 10
        nxt = [c for c in colx if c > cx + 20]
        xend = nxt[0] - 5 if nxt else width
        below = [m for m in nums if abs(round(m[1] / 10) * 10 - cx) <= 10 and m[2] > n[2] + 3]
        yend = min([m[2] for m in below] + [h["y"] for h in hblocks if h["y"] > n[2] and h["x"] <= n[1] + 10] + [10000]) - 2
        d = sorted([x for x in descs if n[1] < x[1] < xend and n[2] - 4 <= x[2] < yend], key=lambda x: (round(x[2]), x[1]))
        cand = [h for h in hblocks if h["y"] < n[2] and h["x"] <= n[1] + 10 and (not right_heads or (h["x"] >= 280) == (n[1] >= 280))]
        head = max(cand, key=lambda h: h["y"])["text"] if cand else ""
        rows.append({"page": pno + 1, "y": round(n[2]), "x": round(n[1]), "number": n[3], "desc": clean(" ".join(x[3] for x in d)), "head": clean(head)})
    return rows


def pass_a(pdf, pages):
    doc = pymupdf.open(pdf)
    out = []
    for pno in pages:
        p = doc[pno]
        items = []
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    t = s["text"].strip()
                    if not t:
                        continue
                    f, sz = s["font"], round(s["size"])
                    if f.startswith("CenturyGothic-Bold") and sz == 11 and s["color"] == 33723 and NUM.match(t):
                        items.append(("num", s["bbox"][0], s["bbox"][1], t))
                    elif f.startswith("CenturyGothic-Bold") and sz == 14:
                        items.append(("head", s["bbox"][0], s["bbox"][1], t))
                    elif f.startswith("FranklinGothic-Book") and not f.startswith("FranklinGothic-BookIta") and sz == 10:
                        items.append(("desc", s["bbox"][0], s["bbox"][1], s["text"]))
        out += build(items, pno, p.rect.width)
    return out


def pass_b(pdf, pages):
    out = []
    with pdfplumber.open(pdf) as d:
        for pno in pages:
            p = d.pages[pno]
            cy = float(p.cropbox[1]); cx = float(p.cropbox[0])
            words = p.extract_words(extra_attrs=["fontname", "size", "non_stroking_color"], keep_blank_chars=False, x_tolerance=1.5)
            # group words into same-font runs on a line (like spans)
            runs = []
            for w in sorted(words, key=lambda w: (round(w["top"]), w["x0"])):
                f = w["fontname"].split("+")[-1]
                key = (f, round(w["size"]), round(w["top"]))
                if runs and runs[-1]["key"] == key and w["x0"] - runs[-1]["x1"] < 6:
                    runs[-1]["text"] += " " + w["text"]; runs[-1]["x1"] = w["x1"]
                else:
                    runs.append({"key": key, "x0": w["x0"] - cx, "x1": w["x1"], "top": w["top"] - cy, "text": w["text"],
                                 "color": w["non_stroking_color"]})
            items = []
            for r in runs:
                f, sz, _ = r["key"]; t = r["text"].strip()
                col = tuple(round(c, 2) for c in r["color"]) if isinstance(r["color"], (list, tuple)) else r["color"]
                if f.startswith("CenturyGothic-Bold") and sz == 11 and NUM.match(t) and col != (0, 0, 0, 1) and col != (0,):
                    items.append(("num", r["x0"], r["top"], t))
                elif f.startswith("CenturyGothic-Bold") and sz == 14:
                    items.append(("head", r["x0"], r["top"], t))
                elif f.startswith("FranklinGothic-Book") and not f.startswith("FranklinGothic-BookIta") and sz == 10:
                    items.append(("desc", r["x0"], r["top"], t))
            out += build(items, pno, float(p.width))
    return out


def index_pass(pdf, pages):
    doc = pymupdf.open(pdf)
    idx = {}
    for pno in pages:
        for line in doc[pno].get_text().splitlines():
            m = IDX.match(line.strip())
            if m:
                idx.setdefault(m.group(1), set()).add(int(m.group(2)))
    return idx


def main(pdf, out):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    idx_pages = [i for i in range(doc.page_count) if sum(1 for l in doc[i].get_text().splitlines() if IDX.match(l.strip())) > 20]
    body = [i for i in range(doc.page_count) if i not in idx_pages]
    a, b = pass_a(pdf, body), pass_b(pdf, body)
    # pdfplumber splits words at the fl / fi ligatures ("re fl ex", "white fi nish"), so the passes are compared with
    # whitespace removed; the names written come from pass A (pymupdf keeps the ligature inside the word)
    sq = lambda t: re.sub(r"\s+", "", t)
    key = lambda r: (r["page"], r["number"], sq(r["desc"]), sq(r["head"]))
    ka, kb = sorted(map(key, a)), sorted(map(key, b))
    agree = ka == kb
    idx = index_pass(pdf, idx_pages)
    found = {}
    for r in a:
        found.setdefault(r["number"], set()).add(r["page"] - OFFSET)
    # every number must be in the index, and every page the index gives must be a page the number was read on
    idx_mismatch = sorted(n for n in set(idx) | set(found) if not idx.get(n) or not idx[n] <= found.get(n, set()))
    by_num = {}
    for r in a:
        by_num.setdefault(r["number"], []).append(r)
    rows, held, secs = [], [], {}
    for num, rs in by_num.items():
        descs = {r["desc"] for r in rs}
        if len(descs) > 1:
            held.append({"number": num, "reason": "number printed with two descriptions", "text": " | ".join(sorted(descs))})
            continue
        r = rs[0]
        if not r["desc"]:
            held.append({"number": num, "reason": "no description found", "page": r["page"]})
            continue
        if num in idx_mismatch:
            held.append({"number": num, "reason": "index page disagrees", "found": sorted(found.get(num, [])), "index": sorted(idx.get(num, []))})
            continue
        heads = sorted({x["head"] for x in rs if x["head"]})
        if MARINE.search(r["desc"] + " " + " ".join(heads)):
            held.append({"number": num, "reason": "marine-only (docking / deck lights, marine outlets): out of scope", "page": r["page"]})
            continue
        name = r["desc"] + (" (" + heads[0] + ")" if len(heads) == 1 else (" (" + "; ".join(heads) + ")" if heads else ""))
        secs.setdefault(heads[0] if heads else "", format(len(secs), "x"))
        rows.append((r["page"], num, name, secs[heads[0] if heads else ""]))
    rows.sort()
    lines = [f"{p}|{n}|{num}|{name}|{s}" for n, (p, num, name, s) in enumerate(rows, 1)]
    held += [{"number": n, "reason": "in the index but not read as a number line (printed split across spans)", "index": sorted(idx[n])}
             for n in idx_mismatch if n not in found]
    res = {"doc": sha, "pages": doc.page_count, "agree": agree, "pass_a": len(a), "pass_b": len(b),
           "only_a": sorted(set(ka) - set(kb))[:20], "only_b": sorted(set(kb) - set(ka))[:20],
           "index_numbers": len(idx), "index_mismatch": idx_mismatch,
           "sections": {v: k for k, v in secs.items()}, "rows": "\n".join(lines), "held": held}
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: res[k] for k in ("pass_a", "pass_b", "agree", "index_numbers")} |
                     {"only_a": len(set(ka) - set(kb)), "only_b": len(set(kb) - set(ka)), "index_mismatch": len(idx_mismatch),
                      "rows": len(lines), "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:3])
