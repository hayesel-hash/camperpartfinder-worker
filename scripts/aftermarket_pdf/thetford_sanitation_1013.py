"""Thetford "Spare parts list Sanitation" 1013 (thetfordservicenet.com Spare-list-Sanitation-1013, Ghostscript print, 78 pp)
- the Porta Potti layout only (pages with bold item markers "1." "7a." "20."):
    item | spare part name | Single spare part number | Assembly spare part number | Available in colour number
  plus a "<model> | <name> complete | <number> [(excl. ...)] | <colour>" block under the item list.

Read (both passes must agree):
  * a single spare part number printed on the baseline of an item marker -> row "<name> [<model qualifier>]
    (<page title> item N) [colours: 68/79]"; a "(PP 335)" / "(PP335)" qualifier stays in the description;
  * a "... complete" row of the block under the list -> row "<name> <model> [(excl. ...)] [colours: ...]".
Held (counted, never loaded): numbers in the Assembly column (an assembly covers the item group of a shaded box that the
text layer does not carry), single numbers on a line without an item marker (25818 under 7a), cells holding two numbers.
The other layouts of the compendium (cassette, C200, C400, C250/260, C500, Aqua / Electra Magic pages) are not read.
Colour numbers are Thetford's colour index (p68), kept only as "[colours: ...]"; no colour-suffixed number is formed.
Pass A: pymupdf spans; pass B: pdfplumber words (with font names). Cells = text runs on one baseline split at gaps > 6 pt.
usage: python3 -I thetford_sanitation_1013.py <pdf> <out.json> "<document label>"
"""
import hashlib
import json
import re
import sys
from collections import Counter

import pdfplumber
import pymupdf

ITEM = re.compile(r"^\d{1,3}[a-z]?\.$")
CELLNUM = re.compile(r"^(?:\((?P<q1>[^)]*)\)\s*)?(?P<n>\d{5})(?:\s*\((?P<q2>[^)]*)\))?\*?$")
ANYNUM = re.compile(r"\b\d{5}\b")


def norm(s):
    return " ".join(s.split())


def cells_of(tokens):
    """tokens: (x0, x1, y, text, bold) -> lines: [(y, [cell dict x0, x1, text, bold])]"""
    lines = []
    for t in sorted(tokens, key=lambda t: (t[2], t[0])):
        if lines and abs(lines[-1][0] - t[2]) <= 2.5:  # pdfplumber word bottoms differ by font (bold marker 1.7 pt higher)
            lines[-1][1].append(t)
        else:
            lines.append([t[2], [t]])
    out = []
    for y, toks in lines:
        toks.sort(key=lambda t: t[0])
        cells = []
        for t in toks:
            prev_is_item = cells and cells[-1]["bold"] and ITEM.match(cells[-1]["text"]) and cells[-1]["x0"] < 136
            if cells and t[0] - cells[-1]["x1"] <= 6 and not prev_is_item and not (
                    t[4] and ITEM.match(t[3]) and not cells[-1]["text"].endswith("(+")):
                cells[-1]["text"] = norm(cells[-1]["text"] + (" " if t[0] - cells[-1]["x1"] > 1.2 else "") + t[3])
                cells[-1]["x1"] = t[1]
            else:
                cells.append({"x0": t[0], "x1": t[1], "text": t[3], "bold": t[4]})
        out.append((y, cells))
    return out


def read(lines, cols):
    """cols: dict single, assembly, colour (x of header words). -> rows, holds"""
    sx, ax, cx = cols["single"] - 6, cols["assembly"] - 6, cols["colour"] - 6
    rows, holds = [], []
    item_lines = [i for i, (y, cs) in enumerate(lines) if cs and cs[0]["bold"] and ITEM.match(cs[0]["text"]) and cs[0]["x0"] < 136]
    if not item_lines:
        return rows, holds
    last_item_y = lines[item_lines[-1]][0]
    model = None
    for i, (y, cs) in enumerate(lines):
        if y < lines[item_lines[0]][0] - 2:
            continue
        is_item = i in item_lines
        if y <= last_item_y + 14:
            name = norm(" ".join(c["text"] for c in cs if (c["x0"] >= 136 or not is_item) and c["x0"] < sx and not (is_item and c is cs[0])))
            single = [c["text"] for c in cs if sx <= c["x0"] < ax]
            assembly = [c["text"] for c in cs if ax <= c["x0"] < cx]
            colour = [c["text"] for c in cs if c["x0"] >= cx and re.fullmatch(r"\d{2}(?:/\d{2})*", c["text"])]
            for a in assembly:
                for n in ANYNUM.findall(a):
                    holds.append({"num": n, "why": "assembly column (item group not in the text layer)"})
            for s in single:
                m = CELLNUM.match(s)
                if not m or len(ANYNUM.findall(s)) != 1:
                    for n in ANYNUM.findall(s):
                        holds.append({"num": n, "why": "cell not one number: " + s})
                    continue
                if not is_item:
                    holds.append({"num": m.group("n"), "why": "single number on a line without an item marker"})
                    continue
                q = m.group("q1") or m.group("q2")
                d = name.rstrip("*").strip() + (f" ({q})" if q else "")
                rows.append((m.group("n"), d, cs[0]["text"].rstrip("."), "/".join(colour)))
        else:
            # "<model> | <name> complete | <number> [(excl. ...)] | <colour>" block
            texts = [c["text"] for c in cs]
            nums = [c for c in cs if ANYNUM.search(c["text"])]
            names = [c["text"] for c in cs if "complete" in c["text"].lower()]
            mods = [c["text"] for c in cs if c["x0"] < 200 and re.match(r"^(Porta Potti|PP) \d", c["text"])]
            if mods:
                model = mods[0]
            if len(nums) >= 1 and len(names) == 1:
                cell = nums[0]["text"]
                m = re.match(r"^(\d{5})(?:\s*\((.*)\))?$", cell)
                colour = [c["text"] for c in cs if c["x0"] > nums[0]["x1"] and re.fullmatch(r"\d{2}(?:/\d{2})*", c["text"])]
                if m and len(nums) == 1 and names[0].count("complete") == 1:
                    d = names[0].rstrip(":") + (f" ({m.group(2)})" if m.group(2) else "")
                    rows.append((m.group(1), d, "complete" + (f": {model}" if model else ""), "/".join(colour)))
                else:
                    for n in ANYNUM.findall(" ".join(texts)):
                        holds.append({"num": n, "why": "complete-block line not read: " + " | ".join(texts)})
    return rows, holds


def header_cols(tokens):
    hx = {}
    for x0, x1, y, t, b in tokens:
        if t.startswith("Single") and "single" not in hx:
            hx["single"] = x0
        elif t.startswith("Assembly") and "assembly" not in hx:
            hx["assembly"] = x0
        elif t.startswith("Available") and "colour" not in hx:
            hx["colour"] = x0
    return hx if len(hx) == 3 else None


def pass_a(page):
    toks = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                t = norm(s["text"])
                if t:
                    toks.append((s["bbox"][0], s["bbox"][2], round(s["origin"][1], 1), t, "Bold" in s["font"]))
    cols = header_cols(toks)
    if not cols:
        return None, [], []
    r, h = read(cells_of(toks), cols)
    return cols, r, h


def pass_b(page):
    ws = page.extract_words(x_tolerance=1.5, extra_attrs=["fontname"])
    toks = [(w["x0"], w["x1"], round(w["bottom"], 1), w["text"], "Bold" in w["fontname"]) for w in ws]
    # pdfplumber gives one token per word; header words "Single" / "Assembly" / "Available" are whole words already
    cols = header_cols(toks)
    if not cols:
        return None, [], []
    r, h = read(cells_of(toks), cols)
    return cols, r, h


def main(pdf, out, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    sections, rows, holds, diffs = {}, [], [], []
    with pdfplumber.open(pdf) as pl:
        for pno in range(doc.page_count):
            ca, ra, ha = pass_a(doc[pno])
            cb, rb, hb = pass_b(pl.pages[pno])
            if not ra and not rb:
                continue
            if Counter(ra) != Counter(rb):
                diffs.append({"page": pno + 1, "only_a": [list(x) for x in (Counter(ra) - Counter(rb))],
                              "only_b": [list(x) for x in (Counter(rb) - Counter(ra))]})
            title = next((norm(l) for l in doc[pno].get_text().split("\n") if norm(l) and not l.startswith("For colour")
                          and not re.fullmatch(r"[\d\s.]+", l)), f"page {pno + 1}")
            sec = str(len(sections)); sections[sec] = f"{label}: {title}"
            cb_ = Counter(rb)
            k = 0
            for r in ra:
                if cb_[r] <= 0:
                    continue
                cb_[r] -= 1
                n, d, item, colour = r
                k += 1
                where = f"{title} item {item}" if not item.startswith("complete") else (title + item[8:].replace(": ", ", ", 1) if ":" in item else title)
                rows.append([pno + 1, k, n, f"{d} ({where})" + (f" [colours: {colour}]" if colour else ""), sec])
            for h in ha:
                holds.append(dict(h, page=pno + 1))
    by = {}
    for r in rows:
        by.setdefault(r[2], set()).add(re.sub(r" \(.*$", "", r[3]).lower())
    two = {n for n, s in by.items() if len(s) > 1}
    keep = [r for r in rows if r[2] not in two]
    for r in rows:
        if r[2] in two:
            holds.append({"num": r[2], "page": r[0], "why": "number printed with two names: " + "; ".join(sorted(by[r[2]]))})
    res = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "diffs": diffs, "sections": sections,
           "rows": "\n".join("|".join(map(str, r)) for r in keep), "holds": holds,
           "numbers": len({r[2] for r in keep})}
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"doc": sha[:16], "agree": not diffs, "rows": len(keep), "numbers": res["numbers"], "holds": len(holds),
                      "diff_pages": [d["page"] for d in diffs]}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
