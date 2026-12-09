"""Reader for the LaSalle Bristol "Utopia" RV faucet catalog (REV 04/2021, 40 pp, text layer; checked against page images).

One product per page: a 21 pt bold title in the right-hand column (one or two lines), a 13 pt "Part Number: <n>" line under it,
then labelled 12 pt specification lines (Standards / Material / Flow Rate / Dimensions / Warranty).  The 21 pt section label
(LAVATORY FAUCETS, KITCHEN FAUCETS, TUB & SHOWER, HARDWARE & ACCESSORIES) sits top left and is not part of the title.
Name = title + ", " + the Material value (+ the 8 pt note printed after the number, e.g. "(without Overflow)").
"<n>  |  <name>" lines (Industrial Bath Hardware, p37) give their own names, prefixed by the page title.
Held: bare numbers printed under finish swatches (pp 11, 30, 33, 34 - finish shown only by position) and numbers with an
"xx" placeholder (271361521xx).

Pass A = pymupdf spans, pass B = pdfplumber words grouped by size and baseline; rows are compared and must agree.
Rows in the supplied-lane format page|n|number|description|section.

usage: python3 -I lasalle_utopia_pages.py <pdf> <out.json>"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^(?=(?:\D*\d){5})[0-9A-Z][0-9A-Z/]{6,15}$")


def sq(t):
    return " ".join(t.split())


def build(lines, pno):
    """lines: (x0, y0, size, text) one per printed line, reading order"""
    rows, held = [], []
    right = [l for l in lines if l[0] > 400]
    pn = [l for l in right if l[3].startswith("Part Number:")]
    titles = [l for l in right if l[2] > 20 and 110 < l[1] < (pn[0][1] if pn else 220)]
    title = sq(" ".join(l[3] for l in sorted(titles, key=lambda l: l[1])))
    mat = ""
    ml = [l for l in right if l[3] == "Material"]
    if ml:
        nxt = sorted([l for l in right if l[1] > ml[0][1] + 5 and abs(l[0] - ml[0][0]) < 3], key=lambda l: l[1])
        # the value may wrap onto a second Light line before the next bold label
        labels = ("Standards", "Flow Rate", "Dimensions", "Warranty")
        vals = []
        for l in nxt:
            if l[3] in labels:
                break
            vals.append(l[3])
        mat = sq(" ".join(vals))
    if pn:
        txt = sq(pn[0][3][len("Part Number:"):])
        nums = [t.strip() for t in txt.split("|")]
        note = sq(" ".join(l[3] for l in right if abs(l[1] - pn[0][1]) < 6 and l[2] < 10))
        for k, n in enumerate(nums):
            if NUM.match(n):
                name = title + (", " + mat if mat else "")
                if note and k == len(nums) - 1:
                    name += " " + note
                rows.append({"page": pno + 1, "number": n, "name": name})
            elif n:
                held.append({"page": pno + 1, "number": n, "reason": "placeholder / not a complete number"})
    for l in lines:
        if l[0] < 400 and l[2] < 11 and "|" in l[3]:
            a, b = [sq(x) for x in l[3].split("|", 1)]
            if NUM.match(a):
                rows.append({"page": pno + 1, "number": a, "name": sq(title + " - " + b)})
        elif l[0] < 400 and l[2] < 11 and NUM.match(l[3].strip()):
            held.append({"page": pno + 1, "number": l[3].strip(), "reason": "bare number under finish swatches"})
    return rows, held


def pass_a(pdf):
    rows, held = [], []
    for pno, p in enumerate(pymupdf.open(pdf)):
        lines = []
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if s["text"].strip():
                        lines.append((s["bbox"][0], s["bbox"][1], round(s["size"], 1), s["text"].strip()))
        r, h = build(lines, pno); rows += r; held += h
    return rows, held


def pass_b(pdf):
    rows, held = [], []
    with pdfplumber.open(pdf) as d:
        for pno, p in enumerate(d.pages):
            ws = p.extract_words(extra_attrs=["size"], keep_blank_chars=False, x_tolerance=2)
            groups = []
            for w in sorted(ws, key=lambda w: (round(w["size"], 1), round(w["top"]), w["x0"])):
                k = (round(w["size"], 1), round(w["top"]))
                if groups and groups[-1]["k"][0] == k[0] and abs(groups[-1]["k"][1] - k[1]) <= 1 and w["x0"] - groups[-1]["x1"] < 15:
                    groups[-1]["t"] += " " + w["text"]; groups[-1]["x1"] = w["x1"]
                else:
                    groups.append({"k": k, "x0": w["x0"], "x1": w["x1"], "top": w["top"], "t": w["text"]})
            lines = [(g["x0"], g["top"], g["k"][0], g["t"]) for g in sorted(groups, key=lambda g: (g["top"], g["x0"]))]
            r, h = build(lines, pno); rows += r; held += h
    return rows, held


def main(pdf, out):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    (a, ha), (b, hb) = pass_a(pdf), pass_b(pdf)
    key = lambda r: (r["page"], r["number"], re.sub(r"\s+", "", r["name"]))
    ka, kb = sorted(map(key, a)), sorted(map(key, b))
    by = {}
    for r in a:
        by.setdefault(r["number"], []).append(r)
    rows, held = [], list(ha)
    for num, rs in by.items():
        if len({r["name"] for r in rs}) > 1:
            held.append({"number": num, "reason": "number printed with two names"}); continue
        rows.append((rs[0]["page"], num, rs[0]["name"].replace("|", "/")))
    rows.sort()
    lines = [f"{p}|{n}|{num}|{name}|0" for n, (p, num, name) in enumerate(rows, 1)]
    res = {"doc": sha, "pages": pymupdf.open(pdf).page_count, "agree": ka == kb and sorted(map(str, ha)) == sorted(map(str, hb)),
           "pass_a": len(a), "pass_b": len(b), "only_a": sorted(set(ka) - set(kb)), "only_b": sorted(set(kb) - set(ka)),
           "sections": {"0": "LaSalle Bristol Utopia RV faucet catalog"}, "rows": "\n".join(lines), "held": held}
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({"pass_a": len(a), "pass_b": len(b), "agree": res["agree"], "rows": len(lines), "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:3])
