"""Eberspaecher North America product catalogue 2022: accessory pages with a "Part number" column.

Layout (catalogue pp 30-74: controls, testers, fuel system, mounting parts, fuses, terminals, exhaust, ducting,
intake, coolant pumps, plumbing): blocks separated by full-width horizontal rules; the product heading is printed
top-left of the block (8.5 pt, x < 70) with an optional 6 pt sub-heading under it; each variant line is
right-aligned just left of the heater-compatibility columns (rotated labels) and its number sits on the same
baseline in the "Part number" column. Numbers are printed dotted (20.2900.20.0067) or spaced (360 75 300).

Pass A: pymupdf spans + drawings. Pass B: pdfplumber words / chars + lines / rects. A row is kept only when both
passes give the same (page, number, description). Spaced numbers are stored in Eberspaecher's dotted form
(Larry, 27 Nov: 8 digits "152 00 139" -> 152.00.139, 12 digits -> 25.2069.99.0600, other spaced shapes -> dots in
place of the spaces); the printed form is kept in the description.

Held (reported, not loaded): a number printed with two different descriptions, two numbers with the same
description, blocks with no heading, numbers of other shapes.

usage: python3 -I eberspaecher_na_accessory_tables.py <pdf> <first_page> <last_page> <out.json>
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

DOTTED = re.compile(r"^\d{2}\.\d{4}\.\d{2}\.\d{4}$")
SPACED = re.compile(r"^(\d{3} \d{2} \d{3}|\d{2} \d{4} \d{2} \d{2} \d{2})$")
SEVEN = re.compile(r"^\d{7}$")
LEAD = re.compile(r"^(\d{2}\.\d{4}\.\d{2}\.\d{4}|\d{3} \d{2} \d{3}|\d{2} \d{4} \d{2} \d{2} \d{2}|\d{7})(?=\s|$)(.*)$")
TAB_X = 580.0
SKIP_FONTS = ("Light", "ThC", "EuropeanPi", "Dingbat")  # drawing labels, notes, callout glyphs
HEAD_X = 70.0


def norm_number(printed):
    printed = re.sub(r"\s+", " ", printed.strip())
    if DOTTED.match(printed) or SEVEN.match(printed):
        return printed, None
    if SPACED.match(printed):
        g = printed.split(" ")
        if len(g) == 5:  # 25 2069 99 06 00 -> 25.2069.99.0600
            return f"{g[0]}.{g[1]}.{g[2]}.{g[3]}{g[4]}", printed
        return ".".join(g), printed
    return None, printed


def clean(t):
    t = t.replace(" ", " ").replace("|", "/")
    t = re.sub(r"(?:(?<=\s)|^)(\*+|~)(?=\s|$)", " ", t)  # legend marks (restricted use, footnote stars)
    return re.sub(r"\s+", " ", t).strip(" ,")


def strip_callout(t):
    """Drop a leading drawing callout ("3 Flexible Air Hose", "4.1 Protective Grill")."""
    return re.sub(r"^\d{1,2}(\.\d)?\s+(?=[A-Z0-9“\"])", "", t)


def describe(heading, sub, variant, printed):
    name = heading
    if sub:
        name += f" {sub}" if sub.startswith("(") and sub.endswith(")") else f" ({sub})"
    if variant:
        name += f", {variant}"
    if printed:
        name += f" [printed {printed}]"
    return name


def assemble(page_no, pn_x, tick_x, hl, items, numbers):
    """items: dicts x0,x1,y0,y1,size,text,light. numbers: (y0,y1,x0,printed). Returns rows / held."""
    rows, held = [], []
    hl = sorted(hl)
    for (ny0, ny1, nx0, text) in numbers:
        m = LEAD.match(re.sub(r"[ \t]+", " ", text.strip()))
        if not m:
            held.append({"page": page_no, "printed": text, "why": "number shape"})
            continue
        printed, rest = m.group(1), m.group(2).strip()
        num, sp = norm_number(printed)
        if rest and not re.fullmatch(r"[a-h\u2460-\u2469]", rest):
            held.append({"page": page_no, "number": num, "why": "text beside the number", "printed": text})
            continue
        top = max([y for y in hl if y < ny0 + 1] or [0.0])
        bot = min([y for y in hl if y > ny1 - 1] or [10000.0])
        cy = (ny0 + ny1) / 2
        blk = [it for it in items if it["y0"] >= top - 0.5 and it["y1"] <= bot + 0.5 and it["x1"] < pn_x - 2]
        cand = sorted([it for it in blk if it["x0"] < HEAD_X and 7.8 <= it["size"] <= 9.2 and not it["light"]
                       and it["y0"] <= ny0 + 2], key=lambda it: (round(it["y0"]), it["x0"]))
        heads = []  # nearest contiguous group of heading lines above the number
        for it in reversed(cand):
            if not heads or heads[0]["y0"] - it["y0"] <= 12.5:
                heads.insert(0, it)
            else:
                break
        hy = heads[-1]["y0"] if heads else 0
        subs = sorted([it for it in blk if it["x0"] < HEAD_X and 5.5 <= it["size"] <= 6.6 and not it["light"]
                       and hy < it["y0"] <= min(ny0 + 12, hy + 30)], key=lambda it: (round(it["y0"]), it["x0"]))
        var = sorted([it for it in blk if abs((it["y0"] + it["y1"]) / 2 - cy) < 2.5 and it["x0"] >= HEAD_X
                      and it["x1"] <= tick_x + 1 and 7.8 <= it["size"] <= 9.2 and not it["light"]], key=lambda it: it["x0"])
        if any(abs((it["y0"] + it["y1"]) / 2 - cy) < 2.5 for it in cand):
            held.append({"page": page_no, "number": num, "why": "left-column text on the number line"})
            continue
        heading = strip_callout(clean(" ".join(it["text"] for it in heads)))
        sub = clean(" ".join(it["text"] for it in subs))
        run = []  # the right-aligned run that ends at the compatibility columns; stray drawing labels left out
        for it in reversed(var):
            if (not run and tick_x - it["x1"] < 25) or (run and run[0]["x0"] - it["x1"] < 18):
                run.insert(0, it)
            elif run:
                break
        variant = clean(" ".join(it["text"] for it in run))
        if not heading:
            held.append({"page": page_no, "number": num, "why": "no heading in block"})
            continue
        if variant and re.search(r"\bfor \d{2}\.\d{4}\.", variant):
            # e.g. p31 "Push button with 24" leads for 25.2800.70.3030" under "Programmable Timer with LVD":
            # an accessory of another numbered part, so heading + line would misdescribe it
            held.append({"page": page_no, "number": num, "why": "variant line names its own product"})
            continue
        rows.append({"page": page_no, "number": num, "description": describe(heading, sub, variant, sp),
                     "block": round(top, 1)})
    return rows, held


def pass_a(path, first, last):
    d = pymupdf.open(path)
    out = []
    for pno in range(first, last + 1):
        p = d[pno - 1]
        items, rot, pnx = [], [], None
        for b in p.get_text("rawdict")["blocks"]:
            for ln in b.get("lines", []):
                for s in ln["spans"]:
                    ink = [c for c in s["chars"] if c["c"].strip()]
                    t = "".join(c["c"] for c in s["chars"]).strip()
                    if not t or not ink:
                        continue
                    # x extent of the printed glyphs only: a span's bbox also covers trailing spaces / tabs, which pushed
                    # p59 variant lines ("d = 90 mm (3.5”)      \t \t") past the first compatibility column (29 Nov)
                    x0, y0, x1, y1 = ink[0]["bbox"][0], s["bbox"][1], ink[-1]["bbox"][2], s["bbox"][3]
                    if ln["dir"] != (1.0, 0.0):
                        rot.append((s["bbox"][0], s["bbox"][3]))
                        continue
                    if t.startswith("Part number") and y0 < 300:
                        pnx = x0
                    items.append({"x0": x0, "x1": x1, "y0": y0, "y1": y1, "size": s["size"], "text": t,
                                  "light": any(k in s["font"] for k in SKIP_FONTS)})
        if pnx is None:
            continue
        # compatibility-column labels only: rotated text in the header band left of "Part number" (not drawing labels)
        cols = [x for x, y in rot if pnx - 160 < x < pnx and y < 260]
        tick = min(cols) if cols else pnx - 10
        hl = [dr["rect"].y0 for dr in p.get_drawings() if dr["rect"].height < 1.5 and dr["rect"].width > 200]
        nums = []
        for b in p.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                if ln["dir"] != (1.0, 0.0) or ln["bbox"][1] <= 215:
                    continue
                # only the spans in the number column: the last compatibility column's tick glyphs ("~", "#", "E")
                # and tab spans can share the number's line, which then starts left of the column (p33-p68, 29 Nov)
                sps = [sp for sp in ln["spans"] if pnx - 8 <= sp["bbox"][0] <= TAB_X]
                if not sps:
                    continue
                t = "".join(sp["text"] for sp in sps).strip()
                if re.match(r"^\d", t):
                    nums.append((ln["bbox"][1], ln["bbox"][3], sps[0]["bbox"][0], t))
        items = [it for it in items if it["x0"] < pnx - 8]
        r, h = assemble(pno, pnx, tick, hl, items, nums)
        out.append((pno, r, h))
    return out


def pass_b(path, first, last):
    out = []
    with pdfplumber.open(path) as pdf:
        for pno in range(first, last + 1):
            p = pdf.pages[pno - 1]
            words = p.extract_words(keep_blank_chars=False, use_text_flow=False, extra_attrs=["size", "fontname"],
                                    x_tolerance=1.5)
            up = [w for w in words if w.get("upright", True)]
            rot = [(c["x0"], c["bottom"]) for c in p.chars if not c.get("upright", True)]
            pnw = [w for w in up if w["text"] == "Part" and w["top"] < 300]
            pnx = None
            for w in pnw:
                if any(v["text"] == "number" and abs(v["top"] - w["top"]) < 1 and 0 < v["x0"] - w["x1"] < 6 for v in up):
                    pnx = w["x0"]
            if pnx is None:
                continue
            cols = [x for x, y in rot if pnx - 160 < x < pnx and y < 260]
            tick = min(cols) if cols else pnx - 10
            hl = [ln["top"] for ln in p.lines if abs(ln["top"] - ln["bottom"]) < 1.5 and ln["x1"] - ln["x0"] > 200]
            hl += [r["top"] for r in p.rects if r["height"] < 1.5 and r["width"] > 200]
            # number column: words right of pnx grouped by line
            col = sorted([c for c in p.chars if c.get("upright", True) and pnx - 8 <= c["x0"] < TAB_X and c["top"] > 215],
                         key=lambda c: (round(c["top"]), c["x0"]))
            lines = []
            for c in col:
                if lines and abs(lines[-1][0]["top"] - c["top"]) < 1.5:
                    lines[-1].append(c)
                else:
                    lines.append([c])
            nums = []
            for ln in lines:
                ln = sorted([c for c in ln if c["text"].strip()], key=lambda c: c["x0"])
                if not ln:
                    continue
                t = ln[0]["text"]  # a space only where the glyph gap is a real word space (> 1 pt), not kerning
                for prev, c in zip(ln, ln[1:]):
                    t += (" " if c["x0"] - prev["x1"] > 1.0 else "") + c["text"]
                if re.match(r"^\d", t):
                    nums.append((min(c["top"] for c in ln), max(c["bottom"] for c in ln), ln[0]["x0"], t))
            # left items: merge words of one line into runs separated by > 6 pt gaps
            left = sorted([w for w in up if w["x0"] < pnx - 8], key=lambda w: (round(w["top"]), w["x0"]))
            items = []
            for w in left:
                light = any(k in w["fontname"] for k in SKIP_FONTS)
                if (items and abs(items[-1]["y0"] - w["top"]) < 1.0 and w["x0"] - items[-1]["x1"] < 6
                        and abs(items[-1]["size"] - w["size"]) < 0.3 and items[-1]["light"] == light):
                    items[-1]["text"] += " " + w["text"]
                    items[-1]["x1"] = w["x1"]
                else:
                    items.append({"x0": w["x0"], "x1": w["x1"], "y0": w["top"], "y1": w["bottom"], "size": w["size"],
                                  "text": w["text"], "light": light})
            r, h = assemble(pno, pnx, tick, hl, items, nums)
            out.append((pno, r, h))
    return out


def main():
    path, first, last, dst = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    a = {(r["page"], r["number"], r["description"]) for _, rs, _ in pass_a(path, first, last) for r in rs}
    bres = pass_b(path, first, last)
    b = {(r["page"], r["number"], r["description"]) for _, rs, _ in bres for r in rs}
    held = [h for _, _, hs in bres for h in hs]
    seen_b = {}  # every printed occurrence of a number in pass B (loaded or held)
    for _, rs, hs in bres:
        for x in rs + hs:
            if x.get("number"):
                seen_b[x["number"]] = seen_b.get(x["number"], 0) + 1
    agreed = sorted(a & b)
    disagreed = sorted(a ^ b)
    # a number printed with two descriptions anywhere, or one description for two numbers on a page: hold
    by_num, by_desc = {}, {}
    for pg, num, desc in a | b:  # every reading of either pass counts
        by_num.setdefault(num, set()).add(desc)
        by_desc.setdefault((pg, desc), set()).add(num)
    keep = []
    for pg, num, desc in agreed:
        if len(by_num[num]) > 1:
            held.append({"page": pg, "number": num, "why": "printed with different descriptions", "desc": desc})
        elif seen_b.get(num, 0) > sum(1 for x in agreed if x[1] == num):
            held.append({"page": pg, "number": num, "why": "printed again elsewhere and not read the same way there", "desc": desc})
        elif len(by_desc[(pg, desc)]) > 1:
            held.append({"page": pg, "number": num, "why": "same description as another number", "desc": desc})
        else:
            keep.append((pg, num, desc))
    seen, rows = set(), []
    for pg, num, desc in keep:
        if num in seen:
            continue
        seen.add(num)
        rows.append({"page": pg, "number": num, "description": desc})
    json.dump({"doc": sha, "pages": len(pymupdf.open(path)), "rows": rows, "held": held,
               "disagreed": [list(x) for x in disagreed], "agreed": len(agreed)}, open(dst, "w"), indent=1,
              ensure_ascii=False)
    print(json.dumps({"rows": len(rows), "held": len(held), "disagreed": len(disagreed), "agreed": len(agreed)}))


if __name__ == "__main__":
    main()
