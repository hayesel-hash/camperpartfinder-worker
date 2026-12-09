"""Reader for the Isabella "Spare parts and accessories" catalogue 2024 (Isabella A/S, Denmark; 44 pp, A5).

Spare-part pages (checked against page images): each block prints one or more Isabella numbers in 11 pt (the number is two
spans, "9000" thin + "60262" medium; a 6 pt size note such as "(22 mm)" may follow it), and to the right a column of 5.5 pt
language labels UK / DE / NL / DK / SE / FR with one description per language.  Two block columns per page.
The English (UK) description is the name; a size note printed beside a number is appended to that number's name.
A number belongs to the last UK label at or above it in its column.  Numbers printed twice with different names are held.

Pass A = pymupdf spans, pass B = pdfplumber words; rows are compared and must agree.
Rows in the supplied-lane format page|n|number|description|section (section = the page's running heading, if any).

usage: python3 -I isabella_spare_blocks.py <pdf> <out.json>"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^9\d{8}$")


def build(items, pno):
    """items: (x0, y0, x1, size, text, medium)"""
    big = sorted([i for i in items if 10 <= i[3] <= 12], key=lambda i: (i[0], i[1]))
    # join number spans on one line ("9000" + "60262"): each piece takes the piece that starts where it ends
    used, nums = set(), []
    for k, i in enumerate(big):
        if k in used:
            continue
        t, x1 = i[4].strip(), i[2]
        while not NUM.match(t):
            nxt = [(j, w) for j, w in enumerate(big) if j not in used and j != k and abs(w[1] - i[1]) < 3 and -1 <= w[0] - x1 < 3]
            if not nxt:
                break
            j, w = nxt[0]; used.add(j); t += w[4].strip(); x1 = w[2]
        nums.append({"x": i[0], "y": i[1], "x1": x1, "t": t})
    nums = [n for n in nums if NUM.match(n["t"])]
    notes = [i for i in items if 5.8 <= i[3] <= 6.5 and i[4].strip().startswith("(")]
    labels = [i for i in items if 5 <= i[3] <= 6 and i[4].strip() in ("UK", "DE", "NL", "DK", "SE", "FR")]
    small = [i for i in items if 5 <= i[3] <= 6 and i[4].strip() not in ("UK", "DE", "NL", "DK", "SE", "FR") and not i[4].strip().startswith("(")]
    rows = []
    for n in nums:
        uks = [l for l in labels if l[4].strip() == "UK" and 0 < l[0] - n["x"] < 120 and l[1] <= n["y"] + 6]
        if not uks:
            rows.append({"page": pno + 1, "number": n["t"], "desc": "", "note": "", "y": round(n["y"])})
            continue
        uk = max(uks, key=lambda l: l[1])
        nxt = [l for l in labels if abs(l[0] - uk[0]) < 4 and l[1] > uk[1] + 2]
        yend = min([l[1] for l in nxt] + [uk[1] + 30]) - 1.5
        d = sorted([s for s in small if uk[0] + 4 < s[0] < uk[0] + 200 and uk[1] - 2 <= s[1] < yend], key=lambda s: (round(s[1]), s[0]))
        note = sorted([s for s in notes if -2 <= s[1] - n["y"] < 9 and n["x1"] - 2 <= s[0] < uk[0]], key=lambda s: abs(s[1] - n["y"] - 5))
        rows.append({"page": pno + 1, "number": n["t"], "desc": " ".join(" ".join(s[4] for s in d).split()),
                     "note": " ".join(note[0][4].split()) if note else "", "y": round(n["y"])})
    return rows


def pass_a(pdf):
    out = []
    for pno, p in enumerate(pymupdf.open(pdf)):
        items = []
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if s["text"].strip():
                        items.append((s["bbox"][0], s["bbox"][1], s["bbox"][2], round(s["size"], 1), s["text"], "Medi" in s["font"]))
        out += build(items, pno)
    return out


def pass_b(pdf):
    out = []
    with pdfplumber.open(pdf) as d:
        for pno, p in enumerate(d.pages):
            cx, cy = float(p.cropbox[0]), float(p.cropbox[1])
            words = p.extract_words(extra_attrs=["fontname", "size"], x_tolerance=1.2)
            runs = []
            for w in sorted(words, key=lambda w: (round(w["top"]), w["x0"])):
                key = (w["fontname"].split("+")[-1], round(w["size"], 1), round(w["top"]))
                if runs and runs[-1]["key"] == key and w["x0"] - runs[-1]["x1"] < 4:
                    runs[-1]["t"] += " " + w["text"]; runs[-1]["x1"] = w["x1"]
                else:
                    runs.append({"key": key, "x0": w["x0"] - cx, "top": w["top"] - cy, "x1": w["x1"] - cx, "t": w["text"]})
            items = [(r["x0"], r["top"], r["x1"], r["key"][1], r["t"], "Medi" in r["key"][0]) for r in runs]
            out += build(items, pno)
    return out


def main(pdf, out):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    a, b = pass_a(pdf), pass_b(pdf)
    sq = lambda t: re.sub(r"\s+", "", t)
    key = lambda r: (r["page"], r["number"], sq(r["desc"]), sq(r["note"]))
    ka, kb = sorted(map(key, a)), sorted(map(key, b))
    by = {}
    for r in a:
        by.setdefault(r["number"], []).append(r)
    rows, held = [], []
    for num, rs in by.items():
        names = {(r["desc"] + (" " + r["note"] if r["note"] else "")) for r in rs}
        if len(names) > 1:
            held.append({"number": num, "reason": "number printed with two names", "text": " | ".join(sorted(names))}); continue
        name = names.pop()
        if not rs[0]["desc"]:
            held.append({"number": num, "reason": "no UK description found", "page": rs[0]["page"]}); continue
        rows.append((rs[0]["page"], rs[0]["y"], num, name.replace("|", "/")))
    rows.sort()
    lines = [f"{p}|{n}|{num}|{name}|0" for n, (p, _, num, name) in enumerate(rows, 1)]
    res = {"doc": sha, "pages": pymupdf.open(pdf).page_count, "agree": ka == kb, "pass_a": len(a), "pass_b": len(b),
           "only_a": sorted(set(ka) - set(kb))[:20], "only_b": sorted(set(kb) - set(ka))[:20],
           "sections": {"0": "Isabella spare parts"}, "rows": "\n".join(lines), "held": held}
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({"pass_a": len(a), "pass_b": len(b), "agree": ka == kb, "only_a": len(set(ka) - set(kb)),
                      "only_b": len(set(kb) - set(ka)), "rows": len(lines), "held": len(held)}))


if __name__ == "__main__":
    main(*sys.argv[1:3])
