"""Thetford legacy refrigeration "SPARE PARTS LIST REFRIGERATION" (N80-N180, LO- / LE- drawing codes; ChatGPT splits
"Thetford - Legacy Refrigerator Spare Parts and LE439 Gas Valve Conversion Catalogue - pp NNN-MMM").

Layout per table page: heading "<group> (LO-001)", header "Single spare part number" (x~262) / "Assembly spare part number"
(x~403); rows: item no. (x~82, vertically centred) | name (x~104) with bullet notes ("Not for N98 or N115",
"As from July 1st 2005") | single number(s) | assembly number(s). Cells of one row are centred on the item number, so a
row band runs half-way to the neighbouring item numbers.

Loaded (both passes must agree): a row whose single cell holds exactly one 6-digit number and nothing else number-like
-> "<name> [<notes>] (<heading> item N)". Held (counted): 8-digit colour forms "62302607 (Light grey)" (Thetford
colour-suffix question, waiting on Larry), assembly-column numbers (group span not printed), cells with several numbers.
Pass A: pymupdf spans; pass B: pdfplumber words. usage: python3 -I thetford_legacy_fridge_list.py <pdf> <out.json> "<label>"
"""
import hashlib
import json
import re
import sys
from collections import Counter

import pdfplumber
import pymupdf

ITEMNO = re.compile(r"^\d{1,2}[A-Z]?$")
SIX = re.compile(r"^\d{6}$")
NUMLIKE = re.compile(r"\d{6,}")


def norm(s):
    return " ".join(s.replace("", " ").split())


def read(toks, page_text_heading):
    """toks: (x0, ycentre, text). -> rows, holds"""
    hdr = {t[2].split()[0]: t for t in toks if t[2].startswith(("Single", "Assembly"))}
    if "Single" not in hdr or "Assembly" not in hdr:
        return [], []
    sx, ax, top = hdr["Single"][0] - 6, hdr["Assembly"][0] - 6, max(hdr["Single"][1], hdr["Assembly"][1]) + 6
    body = [t for t in toks if t[1] > top]
    items = sorted([t for t in body if t[0] < 98 and ITEMNO.match(t[2])], key=lambda t: t[1])
    rows, holds = [], []
    for i, it in enumerate(items):
        lo = (items[i - 1][1] + it[1]) / 2 if i else it[1] - 8
        hi = (items[i + 1][1] + it[1]) / 2 if i + 1 < len(items) else it[1] + 8
        band = sorted([t for t in body if lo <= t[1] < hi and t is not it], key=lambda t: (round(t[1]), t[0]))
        name = norm(" ".join(t[2] for t in band if 98 <= t[0] < sx))
        single = [norm(t[2]) for t in band if sx <= t[0] < ax]
        assembly = [norm(t[2]) for t in band if t[0] >= ax]
        for a in assembly:
            for n in NUMLIKE.findall(a):
                holds.append({"num": n, "why": "assembly column"})
        nums = [n for s in single for n in NUMLIKE.findall(s)]
        if not nums:
            continue
        names = [t for t in band if 98 <= t[0] < 108]
        if len(names) > 1:
            for n in nums:
                holds.append({"num": n, "why": "several name lines in the row band (variants / notes of other rows)"})
            continue
        if len(nums) == 1 and len(single) == 1 and SIX.match(single[0]) and name:
            rows.append((nums[0], name, it[2]))
        else:
            for n in nums:
                holds.append({"num": n, "why": "colour form (8 digits)" if len(n) == 8 else "single cell not one 6-digit number"})
    return rows, holds


def pass_a(page):
    toks = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = norm("".join(s["text"] for s in l["spans"]))
            if t:
                x0, y0, x1, y1 = l["bbox"]
                toks.append((x0, round((y0 + y1) / 2, 1), t))
    return toks


def pass_b(page):
    ws = page.extract_words(x_tolerance=1.5, keep_blank_chars=False)
    lines = []
    for w in sorted(ws, key=lambda w: (round(w["bottom"]), w["x0"])):
        cy = (w["top"] + w["bottom"]) / 2
        for l in lines:
            if abs(l["cy"] - cy) <= 2 and 0 <= w["x0"] - l["x1"] <= 8:
                l["t"] += " " + w["text"]; l["x1"] = w["x1"]
                break
        else:
            lines.append({"x0": w["x0"], "x1": w["x1"], "cy": cy, "t": w["text"]})
    return [(l["x0"], round(l["cy"], 1), norm(l["t"])) for l in lines]


def heading(page):
    for l in page.get_text("text").split("\n"):
        if norm(l) and "(L" in l:
            return norm(l)
    lines = [norm(l) for l in page.get_text("text").split("\n") if norm(l)]
    return lines[0] if lines else ""


def main(pdf, out, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    sections, rows, holds, diffs = {}, [], [], []
    with pdfplumber.open(pdf) as pl:
        for pno in range(doc.page_count):
            pg = doc[pno]
            head = heading(pg)[:90]
            ra, ha = read(pass_a(pg), head)
            rb, hb = read(pass_b(pl.pages[pno]), head)
            if not ra and not rb and not ha:
                continue
            if Counter(ra) != Counter(rb):
                diffs.append({"page": pno + 1, "only_a": [list(x) for x in Counter(ra) - Counter(rb)],
                              "only_b": [list(x) for x in Counter(rb) - Counter(ra)]})
            sec = str(len(sections)); sections[sec] = f"{label}: {head}"
            cb = Counter(rb); k = 0
            for r in ra:
                if cb[r] > 0:
                    cb[r] -= 1; k += 1
                    rows.append([pno + 1, k, r[0], f"{r[1]} ({head} item {r[2]})", sec])
            holds += [dict(h, page=pno + 1) for h in ha]
    by = {}
    for r in rows:
        by.setdefault(r[2], set()).add(re.sub(r" \(.*$", "", r[3]).lower())
    two = {n for n, s in by.items() if len(s) > 1}
    keep = [r for r in rows if r[2] not in two]
    holds += [{"num": r[2], "page": r[0], "why": "two names: " + "; ".join(sorted(by[r[2]]))} for r in rows if r[2] in two]
    res = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "diffs": diffs, "sections": sections,
           "rows": "\n".join("|".join(map(str, r)) for r in keep), "holds": holds, "numbers": len({r[2] for r in keep})}
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"doc": sha[:16], "agree": not diffs, "rows": len(keep), "numbers": res["numbers"], "holds": len(holds),
                      "diff_pages": [d["page"] for d in diffs]}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
