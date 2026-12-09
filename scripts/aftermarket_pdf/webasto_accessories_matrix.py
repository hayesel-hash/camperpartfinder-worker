"""Webasto "Accessories Catalog Heating solutions 2016/2017" (cars, trucks, RVs; spreads of two printed pages, distributor
copies may carry a www.butlertechnik.com watermark): per half-page table
    [drawing] | <product title bar> / <spec line(s)> | heater-model columns (vertical headers, a square mark per fitting
    heater: Air Top 2000 STC ... Thermo S 230/300/350/400, Dual Top Evo) | Order number
A product block = a bold title bar, then one row per variant (spec text + marks + order number), sometimes followed by
block lines that carry no number ("L = 100, W = 25", "With mounting parts and brackets").

Description of a row = "<title>, <own spec lines>" + " (block also notes: <numberless lines>)" when the block has any
+ " [marked for: <heater models>]" (fitment marks, description only - never interchangeability).
Pass A: pymupdf spans (font names / sizes, vertical header spans, ZapfDingbats marks).
Pass B: pdfplumber words and chars (fontname, upright flag) placed the same way.
Rows are kept only when both passes give the same (number, title, spec, block notes, marked column indexes).
Holds: a row whose number has no title above it in its table, a number printed twice in the document with different
descriptions, a numberless line between two numbered rows of a block (cannot tell which row it belongs to).
usage: python3 -I webasto_accessories_matrix.py <pdf> <out.json> "<document label>"
"""
import hashlib
import json
import re
import sys
from collections import Counter

import pdfplumber
import pymupdf

NUM = re.compile(r"^\d{5,9}[A-Z]?$")
ZW = "​"


def clean(s):
    # zero-width break opportunities after hyphens ("anti-\u200bcorrosion"): pdfplumber turns them into a space
    s = re.sub(r"(\w)- (?=\w)", r"\1-", " ".join(s.replace(ZW, " ").split()))
    return re.sub(r"(\w)/ (?=\w)", r"\1/", s)


def _tables(items, hdrs, cols, width):
    """items: list of dicts {x0, y (baseline), text, bold, kind ('text'|'mark')}; hdrs: [(x0, x1, y_bottom)] of
    'Order number'; cols: [(x_center, y_top, name)] vertical header columns. -> list of rows"""
    rows = []
    for hx0, hx1, hy in hdrs:
        half_left = 0 if hx0 < width / 2 else width / 2
        half_right = width / 2 if hx0 < width / 2 else width
        mycols = sorted([c for c in cols if half_left <= c[0] < hx0 and abs(c[1] - hy) < 120], key=lambda c: c[0])
        if not mycols:
            continue
        mleft = mycols[0][0] - 8
        nexth = min([h[2] for h in hdrs if h is not (hx0, hx1, hy) and half_left <= h[0] < half_right and h[2] > hy + 5]
                    + [10 ** 6])
        body = [it for it in items if hy + 2 < it["y"] < nexth - 40 and half_left <= it["x0"] < half_right]
        desc = [it for it in body if it["kind"] == "text" and mleft - 185 <= it["x0"] < mleft and it["size_ok"]]
        if not desc:
            continue
        dleft = Counter(round(it["x0"]) for it in desc).most_common(1)[0][0]
        desc = [it for it in desc if it["x0"] >= dleft - 2]
        nums = [it for it in body if it["kind"] == "text" and hx0 - 15 <= it["x0"] and NUM.match(it["text"])]
        marks = [it for it in body if it["kind"] == "mark" and mleft <= it["x0"] < hx0]
        # lines of the description column
        lines = []
        for it in sorted(desc, key=lambda t: (t["y"], t["x0"])):
            if lines and abs(lines[-1]["y"] - it["y"]) <= 1.5:
                lines[-1]["text"] += " " + it["text"]; lines[-1]["bold"] = lines[-1]["bold"] and it["bold"]
            else:
                lines.append({"y": it["y"], "text": it["text"], "bold": it["bold"]})
        events = [("L", l["y"], l) for l in lines] + [("N", n["y"], n) for n in nums]
        events.sort(key=lambda e: e[1])
        # a number and its spec line share a baseline to within ~0.1 pt: cluster, then lines before numbers
        clusters = []
        for e in events:
            if clusters and e[1] - clusters[-1][-1][1] <= 1.5:
                clusters[-1].append(e)
            else:
                clusters.append([e])
        events = [e for c in clusters for e in sorted(c, key=lambda e: 0 if e[0] == "L" else 1)]
        title, block, cur, last_y = None, None, None, None
        blocks = []
        for kind, y, obj in events:
            if kind == "L":
                if obj["bold"]:
                    title = clean(obj["text"]); block = {"title": title, "rows": [], "notes": [], "bad": False}
                    blocks.append(block); cur = None; last_y = y
                    continue
                if block is None:
                    continue
                if cur is not None and y - last_y <= 9.5:
                    cur["spec"].append(clean(obj["text"])); last_y = y
                    continue
                # a new spec line at row spacing: belongs to the number on its baseline, if any
                if any(abs(n["y"] - y) <= 2 for n in nums):
                    cur = {"spec": [clean(obj["text"])], "y": y, "num": None}
                    block["rows"].append(cur); last_y = y
                elif block["notes"] and cur is None and y - last_y <= 9.5:
                    block["notes"][-1] += " " + clean(obj["text"]); last_y = y
                else:
                    block["notes"].append(clean(obj["text"])); cur = None; last_y = y
            else:
                if block is None:
                    rows.append({"num": obj["text"], "hold": "no title above the number"}); continue
                r = next((r for r in block["rows"] if r["num"] is None and abs(r["y"] - y) <= 2), None)
                if r is None:
                    r = {"spec": [], "y": y, "num": None}; block["rows"].append(r)
                r["num"] = obj["text"]
                r["marks"] = sorted({min(range(len(mycols)), key=lambda i: abs(mycols[i][0] - m["xc"]))
                                     for m in marks if abs(m["y"] - y) <= 3})
                if block["notes"]:
                    r["after_note"] = True
        for b in blocks:
            for r in b["rows"]:
                if r["num"] is None:
                    continue
                hold = "numberless line between numbered rows of the block" if r.get("after_note") else None
                rows.append({"num": r["num"], "title": b["title"], "spec": " ".join(r["spec"]),
                             "notes": "; ".join(b["notes"]), "marks": tuple(r["marks"]),
                             "models": tuple(mycols[i][2] for i in r["marks"]), "hold": hold})
    return rows


def pass_a(page):
    d = page.get_text("dict")
    items, hdrs, cols = [], [], []
    for b in d["blocks"]:
        for l in b.get("lines", []):
            vertical = abs(l["dir"][0]) < 0.5
            for s in l["spans"]:
                t = clean(s["text"])
                if not t:
                    continue
                x0, y0, x1, y1 = s["bbox"]
                if vertical:
                    cols.append(((x0 + x1) / 2, y1, t)); continue
                if t == "Order number":
                    hdrs.append((x0, x1, y1)); continue
                if "ZapfDingbats" in s["font"]:
                    items.append({"kind": "mark", "x0": x0, "xc": (x0 + x1) / 2, "y": s["origin"][1]}); continue
                items.append({"kind": "text", "x0": x0, "y": s["origin"][1], "text": t, "bold": "Bold" in s["font"],
                              "size_ok": 6.0 <= s["size"] <= 7.0 and "Frutiger" in s["font"] and "Roman" not in s["font"]})
    return _tables(items, hdrs, cols, page.rect.width)


def pass_b(page):
    words = page.extract_words(x_tolerance=1.5, keep_blank_chars=True, extra_attrs=["fontname", "size", "upright"])
    sizes = Counter(round(w["size"], 1) for w in words if w["upright"] and "Light" in w["fontname"])
    body = sizes.most_common(1)[0][0] if sizes else 6.5
    items, hdrs = [], []
    for w in words:
        if not w["upright"]:
            continue
        t = clean(w["text"])
        if not t:
            continue
        if "ZapfDingbats" in w["fontname"]:
            continue
        if t == "Order number":
            hdrs.append((w["x0"], w["x1"], w["bottom"])); continue
        items.append({"kind": "text", "x0": w["x0"], "y": w["bottom"], "text": t, "bold": "Bold" in w["fontname"],
                      "size_ok": abs(w["size"] - body) <= 0.4 and "Roman" not in w["fontname"]})
    for c in page.chars:
        if "ZapfDingbats" in c["fontname"] and c["text"].strip():
            items.append({"kind": "mark", "x0": c["x0"], "xc": (c["x0"] + c["x1"]) / 2, "y": c["bottom"]})
    # vertical header columns: non-upright chars grouped by x0
    cols = {}
    for c in page.chars:
        if not c["upright"] and c["text"].strip():
            k = next((kk for kk in cols if abs(kk - c["x0"]) <= 1.0), c["x0"])
            cols.setdefault(k, []).append(c)
    cl = [((min(c["x0"] for c in cs) + max(c["x1"] for c in cs)) / 2, max(c["bottom"] for c in cs), "")
          for cs in cols.values() if len(cs) >= 3]
    return _tables(items, hdrs, cl, page.width)


def key(r):
    return (r["num"], r.get("title"), r.get("spec"), r.get("notes"), r.get("marks"), r.get("hold"))


def main(pdf, out, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    sections, kept, diffs, held = {}, [], [], []
    with pdfplumber.open(pdf) as pl:
        for pno in range(doc.page_count):
            a = pass_a(doc[pno])
            b = pass_b(pl.pages[pno])
            if not a and not b:
                continue
            ka, kb = Counter(key(r) for r in a), Counter(key(r) for r in b)
            if ka != kb:
                diffs.append({"page": pno + 1, "only_a": [list(map(str, k)) for k in (ka - kb)],
                              "only_b": [list(map(str, k)) for k in (kb - ka)]})
            heads = [clean(s) for s in doc[pno].get_text("text").split("\n")[2:4]]
            sec_title = " / ".join(dict.fromkeys(h for h in heads if h))
            sec = next((k for k, v in sections.items() if v == f"{label}: {sec_title}"), None)
            if sec is None:
                sec = str(len(sections)); sections[sec] = f"{label}: {sec_title}"
            for r in a:
                if kb[key(r)] <= 0:
                    continue
                kb[key(r)] -= 1
                if r["hold"]:
                    held.append({"page": pno + 1, "num": r["num"], "why": r["hold"], "title": r.get("title")})
                    continue
                d = r["title"] + (", " + r["spec"] if r["spec"] else "")
                if r["notes"]:
                    d += f" (block also notes: {r['notes']})"
                if r["models"]:
                    d += " [marked for: " + ", ".join(r["models"]) + "]"
                kept.append((pno + 1, r["num"], d, sec))
    by = {}
    for p, n, d, s in kept:
        by.setdefault(n, set()).add(re.sub(r" \[marked for.*$", "", d).lower())
    two = {n for n, ds in by.items() if len(ds) > 1}
    rows, k = [], Counter()
    for p, n, d, s in kept:
        if n in two:
            held.append({"page": p, "num": n, "why": "number printed with two descriptions", "desc": d}); continue
        k[p] += 1
        rows.append(f"{p}|{k[p]}|{n}|{d}|{s}")
    res = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "diffs": diffs, "sections": sections,
           "numbers": len({r.split('|')[2] for r in rows}), "rows": "\n".join(rows), "held": held}
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"doc": sha[:16], "agree": not diffs, "rows": len(rows), "numbers": res["numbers"], "held": len(held),
                      "diff_pages": [d["page"] for d in diffs]}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
