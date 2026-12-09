"""Thetford "Spare parts list Sanitation" 1013 (Ghostscript print, 78 pp) - the pages WITHOUT a colour column
(cassette C2 / C3 / C4, PP Qube / Excellence, C200, C400, C250 / C260 / C263, C500, Aqua Magic, Electra Magic ...):
    item | spare part name | Single spare part number | Assembly spare part number (shaded group box)
The Porta Potti pages (with an "Available in colour" column) are read by thetford_sanitation_1013.py, not here.

Read (both passes must agree, row for row):
  * single numbers: one number (5, 7 or 8 digits, optionally "(text)") in the Single column on the baseline of a plain item
    marker ("1", "22" + bold "A") -> "<name> [(text)] (<page title> item N)";
  * assembly numbers: a number in the Assembly column inside a filled (shaded) group rectangle; the group = every item
    line whose centre lies inside the tallest filled rectangle around the number -> "Assembly of items a-b: <names>
    (<page title>)"; when one box prints several numbers, each gets "[one of k numbers printed for this group: ...]".
Item names wrapped onto a second line without a marker are joined with " / "; a "Colours available" column (C500 pages)
is kept as "[colours: 62, 127]". A box that prints other text (labels such as "C-version", notes on their own line) is
held, except one "(...)" note directly under the box's only number, which is kept as that number's qualifier.
Held (counted, never loaded): numbers on lines without an item marker (multi-line names, "complete" blocks), dashed or
otherwise non-numeric cells ("31109-62"), cells with two numbers, assembly numbers outside a shaded box, boxes with no
item line inside, numbers printed with two different names in this document.
Pass A: pymupdf spans + get_drawings fills; pass B: pdfplumber words + rects. Columns split half-way between the
"Single ..." header's right edge and the "Assembly ..." header's left edge.
usage: python3 -I thetford_sanitation_1013_groups.py <pdf> <out.json> "<document label>" [n_offset]
"""
import hashlib
import json
import re
import sys
from collections import Counter

import pdfplumber
import pymupdf

ITEM = re.compile(r"^\d{1,3}$")
NUMCELL = re.compile(r"^(?P<n>\d{5}|\d{7}|\d{8})(?:\s*\((?P<q>[^)]*)\))?$")
ANYNUM = re.compile(r"(?<![\d-])\d{5,8}(?![\d])")
NUMLIKE = re.compile(r"\d{4,}")


def norm(s):
    return " ".join(s.split())


def lines_of(tokens):
    """tokens: (x0, x1, yc, text, bold, trailing_space) -> [(yc, [cells])]; a cell = tokens on one line joined across gaps <= 6 pt."""
    lines = []
    for t in sorted(tokens, key=lambda t: (t[2], t[0])):
        if lines and abs(lines[-1][0] - t[2]) <= 2.6:
            lines[-1][1].append(t)
        else:
            lines.append([t[2], [t]])
    out = []
    for y, toks in lines:
        toks.sort(key=lambda t: t[0])
        cells = []
        for t in toks:
            if cells and t[0] - cells[-1]["x1"] <= 6 and not (ITEM.match(cells[-1]["text"]) and cells[-1]["x1"] < 133):
                gap = t[0] - cells[-1]["x1"] > 1.2 or cells[-1]["sp"]
                cells[-1]["text"] = norm(cells[-1]["text"] + (" " if gap else "") + t[3])
                cells[-1]["x1"] = t[1]
                cells[-1]["sp"] = t[5]
            else:
                cells.append({"x0": t[0], "x1": t[1], "text": norm(t[3]), "bold": t[4], "y": t[2], "sp": t[5]})
        out.append((sum(c["y"] for c in cells) / len(cells), cells))
    return out


def header(tokens):
    s = next((t for t in tokens if t[3].startswith("Single")), None)
    a = next((t for t in tokens if t[3].startswith("Assembly")), None)
    if not s or not a or any(t[3].startswith("Available") for t in tokens):
        return None
    if s[0] >= a[0]:
        return None
    c = next((t for t in tokens if t[3].startswith("Colours") and t[0] > a[0]), None)
    return {"y": max(s[2], a[2]), "name_end": s[0] - 4, "split": (s[1] + a[0]) / 2 if s[1] < a[0] else a[0] - 8,
            "colour_x": c[0] - 6 if c else None}


def read(lines, rects, cols):
    rows, holds, items, heads, extras, subrows = [], [], [], [], [], []
    for y, cs in lines:
        if y <= cols["y"] + 4:
            continue
        colours = []
        if cols["colour_x"]:
            colours = [c["text"] for c in cs if c["x0"] >= cols["colour_x"]]
            cs = [c for c in cs if c["x0"] < cols["colour_x"]]
            if not cs:
                continue
        marker = cs[0]["text"] if cs and ITEM.match(cs[0]["text"]) and cs[0]["x1"] < 133 else None
        rest = cs[1:] if marker else cs
        sub = ""
        if marker and rest and rest[0]["bold"] and re.fullmatch(r"[A-Z]", rest[0]["text"].split()[0]):
            sub = rest[0]["text"].split()[0]
            first = rest[0]["text"][len(sub):].strip()
            rest = ([dict(rest[0], text=first)] if first else []) + rest[1:]
        name = norm(" ".join(c["text"] for c in rest if c["x1"] <= cols["name_end"] + 40 and (c["x0"] + c["x1"]) / 2 < cols["name_end"]))
        nums = [c for c in rest if NUMLIKE.search(c["text"]) and (c["x0"] + c["x1"]) / 2 >= cols["name_end"]]
        if marker:
            items.append({"y": y, "item": marker + sub, "name": name})
        elif name and items and not any((c["x0"] + c["x1"]) / 2 < cols["split"] for c in nums):
            # a wrapped / second name line ("Water fill funnel 180mm", "Straight"); assembly numbers may share its baseline
            if items[-1]["name"]:
                items[-1]["name"] += " / " + name
            else:  # marker printed without a name on its baseline: which item the text belongs to is not certain
                items[-1]["name"], items[-1]["late"] = name, True
        consumed = set()
        for c in nums:
            nxt = rest[rest.index(c) + 1] if rest.index(c) + 1 < len(rest) else None
            if nxt and re.fullmatch(r"\([^()]*\)", nxt["text"]) and nxt["x0"] - c["x1"] < 30 and "(" not in c["text"]:
                consumed.add(id(nxt))
        for c in rest:  # bold model sub-headings ("PPQ 335") and any other text inside the assembly column
            if (c["x0"] + c["x1"]) / 2 >= cols["split"] and not NUMLIKE.search(c["text"]) and id(c) not in consumed:
                (heads if c["bold"] else extras).append({"y": y, "xc": (c["x0"] + c["x1"]) / 2, "text": c["text"]})
        for c in nums:
            xc = (c["x0"] + c["x1"]) / 2
            nxt = rest[rest.index(c) + 1] if rest.index(c) + 1 < len(rest) else None
            if nxt and id(nxt) in consumed:
                c = dict(c, text=c["text"] + " " + nxt["text"])  # "9290774" + "(Moon grey)" printed as two runs
            m = NUMCELL.match(c["text"])
            if not m or len(ANYNUM.findall(c["text"])) != 1:
                for n in (ANYNUM.findall(c["text"]) or [c["text"]]):
                    holds.append({"num": n, "why": "cell not one plain number: " + c["text"]})
                continue
            if xc < cols["split"]:
                if not marker and name:
                    subrows.append(y)  # "Motor 12V | 35785" under "28 Pump": a sub-row with its own number
                if not marker or not name or name.count("(") != name.count(")"):
                    holds.append({"num": m.group("n"), "why": "single number on a line without an item marker / name"})
                    continue
                d = name + (f" ({m.group('q')})" if m.group("q") else "") + (f" [colours: {', '.join(colours)}]" if colours else "")
                rows.append(("S", m.group("n"), d, marker + sub, ""))
            else:
                box = [r for r in rects if r[0] - 0.5 <= xc <= r[2] + 0.5 and r[1] - 0.5 <= y <= r[3] + 0.5]
                if not box:
                    holds.append({"num": m.group("n"), "why": "assembly number outside a shaded group box"})
                    continue
                b = max(box, key=lambda r: r[3] - r[1])
                hd = [h for h in heads if b[0] - 0.5 <= h["xc"] <= b[2] + 0.5 and b[1] - 0.5 <= h["y"] < y]
                rows.append(("A", m.group("n"), m.group("q") or "", (round(b[0]), round(b[1]), round(b[2]), round(b[3])),
                             hd[-1]["text"] if hd else "", ", ".join(colours), y, b))
    out = []
    groups = {}
    for r in rows:
        if r[0] == "A":
            groups.setdefault(r[3], []).append(r)
    for r in rows:
        if r[0] == "S":
            out.append((r[1], r[2], r[3]))
            continue
        b = r[3]
        verdict = box_text(r, b, groups, extras, rects)
        if verdict is None:
            continue_hold = True
        else:
            continue_hold = False
            r = r[:2] + ((verdict or r[2]),) + r[3:]
        if continue_hold:
            holds.append({"num": r[1], "why": "assembly box (or a label beside it) prints other text"})
            continue
        inside = [it for it in items if b[1] - 0.5 <= it["y"] <= b[3] + 0.5]
        if any(b[1] - 0.5 <= sy <= b[3] + 0.5 for sy in subrows):
            holds.append({"num": r[1], "why": "assembly box covers an unnumbered sub-row with its own number (e.g. Motor 12V)"})
            continue
        if not inside or any(not it["name"] or it.get("late") or it["name"].count("(") != it["name"].count(")") for it in inside):
            holds.append({"num": r[1], "why": "assembly box with no item line inside, or an unnamed / wrapped item name"})
            continue
        span = inside[0]["item"] if len(inside) == 1 else f"{inside[0]['item']}-{inside[-1]['item']}"
        d = f"Assembly of item{'s' if len(inside) > 1 else ''} {span}: " + ", ".join(it["name"] for it in inside)
        if r[4]:
            d += f" [{r[4]}]"
        if r[2]:
            d += f" ({r[2]})"
        if r[5]:
            d += f" [colours: {r[5]}]"
        k = groups[b]
        if len(k) > 1 and not r[2] and any(x[2] for x in k):
            holds.append({"num": r[1], "why": "variant / colour text beside the number not read (the box's other numbers have one)"})
            continue
        if len(k) > 1:
            d += f" [one of {len(k)} numbers printed for this group: {' / '.join(x[1] for x in k)}]"
        out.append((r[1], d, "assembly " + span))
    return out, holds


def home_box(e, rects):
    box = [r for r in rects if r[0] - 0.5 <= e["xc"] <= r[2] + 0.5 and r[1] - 0.5 <= e["y"] <= r[3] + 0.5]
    return max(box, key=lambda r: r[3] - r[1]) if box else None


def box_text(r, b, groups, extras, rects):
    """Other text in the assembly column that bears on number row r (box b): returns the qualifier to use ("" = none),
    or None when the box must be held. A "(...)" note in the same box is the qualifier of the number on its line (or of
    the box's only number when printed under it); labels in their own number-less box beside it ("C-version") or any
    other text hold the box."""
    numbered = {g for g in groups}
    q = ""
    for e in extras:
        if not (b[1] - 0.5 <= e["y"] <= b[3] + 0.5):
            continue
        hb = home_box(e, rects)
        hb = (round(hb[0]), round(hb[1]), round(hb[2]), round(hb[3])) if hb else None
        if hb is not None and hb != b and hb in numbered:
            continue  # belongs to another numbered box
        if hb == b and re.fullmatch(r"\([^()]*\)", e["text"]):
            same_line = [x for x in groups[b] if abs(x[6] - e["y"]) <= 4.5]
            if len(same_line) == 1:
                if same_line[0][1] == r[1] and not r[2]:
                    q = e["text"][1:-1]
                continue
            if not same_line and len(groups[b]) == 1 and e["y"] > r[6] and not r[2]:
                q = e["text"][1:-1]  # "90703" / "(excluding item 20)" on the next line
                continue
        return None
    return q


def page_title(page):
    for l in page.get_text().split("\n"):
        l = norm(l)
        if l and not l.startswith("For colour") and not re.fullmatch(r"[\d\s.:]+", l) and not l.startswith("Single"):
            return l.replace(" | ", ", ").replace("|", "/")
    return ""


def pass_a(page):
    toks = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                t = norm(s["text"])
                if t:
                    toks.append((s["bbox"][0], s["bbox"][2], round((s["bbox"][1] + s["bbox"][3]) / 2, 1), t, "Bold" in s["font"],
                                 s["text"][-1:].isspace()))
    cols = header(toks)
    if not cols:
        return None, [], []
    rects = [tuple(d["rect"]) for d in page.get_drawings() if d.get("fill") and d["rect"].width > 20 and d["rect"].height > 5
             and min(d["fill"]) < 0.97]
    r, h = read(lines_of(toks), rects, cols)
    return cols, r, h


def pass_b(page):
    ws = page.extract_words(x_tolerance=1.5, extra_attrs=["fontname"])
    toks = [(w["x0"], w["x1"], round((w["top"] + w["bottom"]) / 2, 1), w["text"], "Bold" in w["fontname"], True) for w in ws]
    # pdfplumber splits "Single spare part number" into words; header() needs only the first word of each header
    cols = header(toks)
    if not cols:
        return None, [], []
    ox, oy = page.bbox[0], page.bbox[1]
    rects = [(r["x0"] - ox, r["top"] - oy, r["x1"] - ox, r["bottom"] - oy) for r in page.rects
             if r.get("fill") and r["width"] > 20 and r["height"] > 5]
    r, h = read(lines_of(toks), rects, cols)
    return cols, r, h


def main(pdf, out, label, n_offset=100):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    sections, rows, holds, diffs = {}, [], [], []
    with pdfplumber.open(pdf) as pl:
        for pno in range(doc.page_count):
            ca, ra, ha = pass_a(doc[pno])
            cb, rb, hb = pass_b(pl.pages[pno])
            if not ca and not cb:
                continue
            if Counter(ra) != Counter(rb):
                diffs.append({"page": pno + 1, "only_a": [list(x) for x in (Counter(ra) - Counter(rb))],
                              "only_b": [list(x) for x in (Counter(rb) - Counter(ra))]})
            title = page_title(doc[pno])
            sec = str(len(sections)); sections[sec] = f"{label}: {title}"
            cb_ = Counter(rb)
            k = 0
            for r in ra:
                if cb_[r] <= 0:
                    holds.append({"num": r[0], "page": pno + 1, "why": "read by pass A only"})
                    continue
                cb_[r] -= 1
                n, d, item = r
                k += 1
                where = f"{title} item {item}" if not item.startswith("assembly") else title
                rows.append([pno + 1, n_offset + k, n, f"{d} ({where})".replace("|", "/"), sec])
            for r in (cb_ - Counter()).elements():
                holds.append({"num": r[0], "page": pno + 1, "why": "read by pass B only"})
            for h in ha:
                holds.append(dict(h, page=pno + 1))
    by = {}
    for r in rows:
        by.setdefault(r[2], set()).add(re.sub(r" \([^()]*\)$", "", r[3]).lower())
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
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 100)
