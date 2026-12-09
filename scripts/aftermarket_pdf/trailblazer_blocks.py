"""Trailblazer RV (US distributor) catalogue sections: "#" maker numbers under maker-named product headings.

usage: python3 -I trailblazer_blocks.py <pdf> <makers.json> <out.json>

Layout (FrameMaker, free-form product blocks in up to three columns): a product heading in Helvetica-Narrow-Bold
>= 9.5 pt ("CP PRODUCTS TANK PROBE", "THETFORD AQUA-MAGIC ..."), description text, then item rows:
Trailblazer stock number (Helvetica-Condensed-Bold 8.5 pt, 5 digits) + description + "#<maker number>"
(Helvetica-Condensed-Oblique 8 pt) + carton quantity. Trailblazer stock numbers are never parts.

A row is attributed to a maker only when the NEAREST heading group above it that overlaps it horizontally starts
with a maker name from makers.json (DB manufacturers / aliases, upper-case -> manufacturer) and names no second
maker; rows under a heading that names no maker (e.g. "POLYETHYLENE WASTE HOLDING TANKS") are not attributed
(never inferred). The maker number is the first "#" token on the stock number's baseline right of it, or on the
next line within 14 pt below starting within 25 pt of the stock number's left edge. Cells such as "#110-504 or
#110-509", numbers with spaces, and rows with two "#" tokens are held.
Pass A: pymupdf spans; pass B: pdfplumber words (font + size). Only rows both passes give identically are kept.
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf


def kind(font, size):
    if "Narrow-Bold" in font and size >= 9.5:
        return "H"
    if "Condensed-Bold" in font and 8.0 <= size <= 9.0:
        return "S"
    if ("Condensed-Obli" in font or "Condensed-Oblique" in font) and 7.5 <= size <= 8.5:
        return "N"
    if "Condensed" in font and "Bold" not in font and 7.5 <= size <= 8.5:
        return "D"
    return None


def spans_a(page):
    """Words with pymupdf word boxes; each word also carries its (block, line, word) order key."""
    fonts = {}
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            for sp in ln["spans"]:
                fonts[(round(sp["bbox"][0]), round(sp["bbox"][1]))] = (sp["font"], sp["size"], sp["bbox"])
    out = []
    for x0, y0, x1, y1, t, bno, lno, wno in page.get_text("words"):
        f = None
        for (fx, fy), (font, size, bb) in fonts.items():
            if bb[0] - 0.5 <= x0 and x1 <= bb[2] + 0.5 and bb[1] - 0.5 <= y0 and y1 <= bb[3] + 0.5:
                f = (font, size); break
        k = kind(*f) if f else None
        out.append((k, x0, y0, x1, y1, t, (bno, lno, wno)))
    return out


def spans_b(ppage):
    out = []
    for wd in ppage.extract_words(extra_attrs=["fontname", "size"], keep_blank_chars=False):
        out.append((kind(wd["fontname"], wd["size"]), wd["x0"], wd["top"], wd["x1"], wd["bottom"], wd["text"]))
    return out


def heading_groups(words):
    hw = sorted([w for w in words if w[0] == "H"], key=lambda w: (round(w[2]), w[1]))
    lines = []
    for w in hw:
        for ln in lines:
            if abs(ln["y0"] - w[2]) < 3 and -2 <= w[1] - ln["x1"] < 12:
                ln["x1"] = max(ln["x1"], w[3]); ln["words"].append(w[5]); ln["y1"] = max(ln["y1"], w[4])
                break
        else:
            lines.append({"x0": w[1], "x1": w[3], "y0": w[2], "y1": w[4], "words": [w[5]]})
    lines.sort(key=lambda l: (l["y0"], l["x0"]))
    groups = []
    for ln in lines:
        for g in groups:
            if 0 <= ln["y0"] - g["y1"] < 6 and abs(ln["x0"] - g["x0"]) < 40:
                g["y1"] = ln["y1"]; g["x1"] = max(g["x1"], ln["x1"]); g["text"] += " " + " ".join(ln["words"])
                break
        else:
            groups.append({"x0": ln["x0"], "x1": ln["x1"], "y0": ln["y0"], "y1": ln["y1"], "text": " ".join(ln["words"])})
    return groups


def maker_of(text, makers):
    t = text.upper().replace("’", "'").replace("™", "").replace("®", "")
    hits = [k for k in makers if re.match(re.escape(k) + r"(?![A-Z0-9])", t)]
    if not hits:
        return None, None
    k = max(hits, key=len)
    others = {makers[o] for o in makers if makers[o] != makers[k] and re.search(r"(?<![A-Z0-9])" + re.escape(o) + r"(?![A-Z0-9])", t[len(k):])}
    return makers[k], sorted(others)


def rows_of(words, makers, page):
    groups = heading_groups(words)
    stocks = [w for w in words if w[0] == "S" and re.fullmatch(r"\d{5}", w[5])]
    nums = [w for w in words if w[0] == "N" and w[5].startswith("#")]
    rows, held = [], []
    for s in stocks:
        # same baseline: right of the stock number, close to it, and no other stock number in between
        same = [n for n in nums if abs(n[2] - s[2]) < 3 and n[1] > s[3] and n[1] - s[3] < 230
                and not any(o is not s and abs(o[2] - s[2]) < 3 and s[1] < o[1] < n[1] for o in stocks)]
        nxt = [n for n in nums if 3 <= n[2] - s[2] < 14 and abs(n[1] - s[1]) < 25
               and not any(o is not s and 0 <= n[2] - o[2] < 3 and o[1] < n[1] and n[1] - o[3] < 230 for o in stocks)]
        if len(s) > 6:  # pass A: the first '#' word after the stock number in the same text block
            cand = sorted([n for n in nums if n[6][0] == s[6][0] and n[6][1:] > s[6][1:]], key=lambda n: n[6])[:1]
            if cand and any(o[6][0] == s[6][0] and s[6][1:] < o[6][1:] < cand[0][6][1:] for o in stocks):
                cand = []
        else:
            cand = sorted(same, key=lambda n: n[1])[:1] or sorted(nxt, key=lambda n: (n[2], n[1]))[:1]
        if not cand:
            continue
        n = cand[0]
        line_ns = [m for m in nums if abs(m[2] - n[2]) < 3 and m[1] >= min(s[1], n[1]) and m[1] < n[1] + 200]
        line_ws = [w for w in words if abs(w[2] - n[2]) < 3 and w[1] > n[3] - 1 and w[1] < n[3] + 30]
        num = n[5][1:]
        x0, x1 = min(s[1], n[1]), max(s[3], n[3])
        above = [g for g in groups if g["y1"] <= s[2] + 1 and min(g["x1"], x1) - max(g["x0"], x0) > 15]
        if not above:
            continue
        g = max(above, key=lambda g: g["y1"])
        maker, others = maker_of(g["text"], makers)
        if not maker:
            continue
        if others:
            held.append([page, num, g["text"], "heading names a second maker: " + ", ".join(others)]); continue
        if len(line_ns) > 1 or any(w[5].lower() == "or" for w in line_ws):
            held.append([page, num, g["text"], "several # numbers on the row"]); continue
        if not re.fullmatch(r"[A-Z0-9][A-Z0-9.\-/]*[A-Z0-9]", num) or "/" in num:
            held.append([page, num, g["text"], "number shape (slash / punctuation)"]); continue
        desc = " ".join(w[5] for w in sorted(words, key=lambda w: w[1])
                        if w[0] == "D" and abs(w[2] - s[2]) < 3 and w[1] > s[3] and w[1] < s[3] + 200
                        and (n[2] - s[2] >= 3 or w[1] < n[1]))
        rows.append([page, maker, num, desc.strip(), g["text"].strip()])
    return rows, held


def main(pdf, makers_json, outp):
    makers = json.load(open(makers_json))
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    pl = pdfplumber.open(pdf)
    res = {}
    held_a = []
    for tag in ("a", "b"):
        rows = []
        for i in range(doc.page_count):
            words = spans_a(doc[i]) if tag == "a" else spans_b(pl.pages[i])
            r, h = rows_of(words, makers, i + 1)
            rows += r
            if tag == "a":
                held_a += h
        res[tag] = rows
    ka = [tuple(r[:3]) for r in res["a"]]
    kb = set(tuple(r[:3]) for r in res["b"])
    agree = [r for r in res["a"] if tuple(r[:3]) in kb]
    out = {"doc": sha, "pages": doc.page_count, "rows": agree, "held": held_a,
           "a_only": sorted(set(ka) - kb), "b_only": sorted(kb - set(ka))}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "rows": len(agree), "held": len(held_a), "a_only": out["a_only"][:8],
                      "b_only": out["b_only"][:8]}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])
