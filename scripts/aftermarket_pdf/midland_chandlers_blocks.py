"""Midland Chandlers (Arleigh Group) Equipment Catalogue Issue 24: maker numbers printed in product blocks.

usage: python3 -I midland_chandlers_blocks.py <pdf> <out.json> <first_page>-<last_page> [maker]

Layout (Montserrat, two block columns at x ~150-180 and ~420-450): a block is Bold 8 pt title lines, Light 7 pt
description lines and a Bold 8 pt Midland Chandlers stock code (EC-387, NSA169/KIT, T02125 ...). Stock codes are the
distributor's own and are never parts. Section headings are Medium 10-12 pt lines (the y ~12 running heading and
in-page headings such as "Thetford / Spinflo - Cocina Cooker").

A maker number is read only where the maker is NAMED for the block:
  - the title starts with the maker name ("Thetford Porta Potti Lip Seal (07101)"), or
  - the nearest heading above the block on the same page names the maker ("Thetford / Spinflo ...") and the title
    names no other brand;
and the number is printed as
  - the bracketed number in the title ("Oven Burner Kit (SSPA0191)"), or
  - "<maker> Part Number: X" / "Reference/Manufacturer Number: X" in the description, or
  - a "Comprises:" component "Name (NUMBER) [x N]" in the description (description = the component name).
Blocks whose title bracket and description part number disagree are held (e.g. 16194 vs 16194-62 colour form);
numbers printed with two different names are held; "Kit replaces: NSA169" lines replace the distributor's own stock
codes and are not read. Pass A uses pymupdf line spans, pass B pdfplumber words (font + size) grouped by baseline;
only rows both passes give identically are kept.
"""
import collections
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

BRANDS = ["Thetford", "Spinflo", "Dometic", "Truma", "Alde", "Webasto", "Eberspacher", "Eberspächer", "Whale", "Fiamma",
          "Jabsco", "Belling", "Smev", "Propex", "Carver", "Morco", "Vetus", "Plastimo", "Johnson", "Shurflo", "Flojet",
          "Porta", "Seaflo", "Dometic/Sealand", "SeaLand", "Leisure", "Comet", "Reich"]
NUM = r"[A-Z0-9][A-Z0-9.\-/]*[0-9A-Z]"
PARTNO = re.compile(r"(?:Part Number|part number|Reference/Manufacturer Number)\s*:\s*(" + NUM + ")")
BRACKET = re.compile(r"\((" + NUM + r")\)")
COMP_NUM = re.compile(r"\((" + NUM + r")\)(\s*x\s*\d+)?")


def kind(font, size):
    f = font.split("-")[-1].split(",")[-1]
    if "Bold" in f and "Extra" not in f and "Semi" not in f and 7.5 <= size <= 8.5:
        return "B"
    if "Light" in f and 6.5 <= size <= 7.5:
        return "L"
    if "Medium" in f and 9.5 <= size <= 12.5:
        return "H"
    return None


def col_of(x0):
    if 140 <= x0 < 300:
        return 0
    if 410 <= x0 < 600:
        return 1
    return None


def lines_a(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            sp = [s for s in ln["spans"] if s["text"].strip()]
            if not sp:
                continue
            # a line can carry two kinds (the running "Appliance Spares - " tab in Bold 11 + the Medium 10 heading)
            runs = []
            for s in sp:
                k = kind(s["font"], s["size"])
                if runs and runs[-1][0] == k:
                    runs[-1][2].append(s["text"])
                else:
                    runs.append((k, s["bbox"], [s["text"]]))
            for k, bb, texts in runs:
                text = re.sub(r"\s+", " ", "".join(texts)).strip()
                out.append((k, round(bb[0], 0), round(ln["bbox"][1], 1), text))
    return out


def lines_b(ppage):
    words = ppage.extract_words(extra_attrs=["fontname", "size"], keep_blank_chars=False, use_text_flow=False)
    groups = collections.defaultdict(list)
    for w in words:
        k = kind(w["fontname"], w["size"])
        c = col_of(w["x0"]) if k != "H" else "H"
        groups[(k, c, round(w["bottom"]))].append(w)
    out = []
    for (k, c, _), ws in groups.items():
        ws.sort(key=lambda w: w["x0"])
        # split a baseline group where words are far apart (two blocks side by side in one column never happen;
        # headings may sit beside block lines of the other column)
        cur = [ws[0]]
        parts = []
        for w in ws[1:]:
            if w["x0"] - cur[-1]["x1"] > 40:
                parts.append(cur); cur = [w]
            else:
                cur.append(w)
        parts.append(cur)
        for p in parts:
            out.append((k, round(p[0]["x0"], 0), round(min(w["top"] for w in p), 1), " ".join(w["text"] for w in p)))
    return out


def blocks(lines):
    heads = sorted((y, t) for k, x, y, t in lines if k == "H")
    res = []
    for c in (0, 1):
        col = sorted((y, k, t) for k, x, y, t in lines if k in ("B", "L") and col_of(x) == c and 30 < y < 805)
        cur, state, last_y = None, "start", None
        for y, k, t in col:
            if k == "B":
                if state in ("start", "stock") or (state == "title" and last_y is not None and y - last_y > 14.5):
                    if state == "title" and cur is not None:
                        cur["stock"] = t; state = "stock"; last_y = y; continue
                    cur = {"y": y, "title": [t], "desc": [], "stock": None}
                    res.append(cur); state = "title"
                elif state == "title":
                    cur["title"].append(t)
                elif state == "desc":
                    cur["stock"] = t; state = "stock"
            else:
                if cur is None or state == "stock":
                    continue
                cur["desc"].append(t); state = "desc"
            last_y = y
    for b in res:
        above = [t for y, t in heads if y < b["y"]]
        b["heading"] = above[-1] if above else ""
    return res


def norm_title(t):
    t = " ".join(t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def rows_of(bl, maker, page):
    out, held = [], []
    title = norm_title(bl["title"])
    desc = re.sub(r"\s+", " ", " ".join(bl["desc"])).strip()
    first = title.split(" ")[0]
    named_brand = next((b for b in BRANDS if title.lower().startswith(b.lower())), None)
    if named_brand:
        if named_brand.lower() != maker.lower():
            return out, held
    else:
        if maker.lower() not in bl["heading"].lower():
            return out, held
        if any(re.search(r"\b" + re.escape(b) + r"\b", title, re.I) for b in BRANDS if b.lower() != maker.lower()):
            held.append([page, "", title, "title names another brand under a %s heading" % maker])
            return out, held
    tb = BRACKET.findall(title)
    pn = PARTNO.findall(desc)
    name = re.sub(r"\s*\(" + NUM + r"\)", "", title).strip()
    if name.lower().startswith(maker.lower() + " "):
        name = name[len(maker) + 1:]
    main = None
    if tb and pn and set(tb) != set(pn):
        held.append([page, "/".join(tb + pn), title, "title bracket and description part number differ"])
        return out, held
    nums = list(dict.fromkeys(tb + pn))
    if len(nums) > 1:
        held.append([page, "/".join(nums), title, "several numbers for one title"])
        return out, held
    ctx = re.sub(r"\s+", " ", bl["heading"]).strip() if not named_brand else ""
    if nums:
        main = nums[0]
        d = name + (" (" + ctx + ")" if ctx else "")
        out.append([page, main, d])
    m = re.search(r"Comprises:\s*(.*?)(?:Kit replaces|Replaces|$)", desc)
    if m:
        body = m.group(1)
        start = 0
        for cm in COMP_NUM.finditer(body):
            cname, cnum = body[start:cm.start()], cm.group(1)
            start = cm.end()
            cname = re.sub(r"^[\s,.;]*(?:and\s+)?", "", cname)
            cname = re.sub(r"^(?:x\s*\d+\s+|\d+\s*x\s+)", "", cname, flags=re.I).strip(" ,.;")
            cname = re.sub(r"\s+x\s*\d+$", "", cname, flags=re.I).strip(" ,.;")
            if cnum == main:
                continue
            if len(cname) < 3 or "(" in cname or ")" in cname or "," in cname or re.search(r"\d{4}|[A-Z]{2,}\d{3}", cname):
                held.append([page, cnum, cname, "component name unclear"])
                continue
            out.append([page, cnum, "%s (component of %s%s)" % (cname[0].upper() + cname[1:], (main + " ") if main else "", name)])
        if body.count("(") != body.count(")"):
            held.append([page, "", title, "unbalanced bracket in component list (some components not read)"])
    return out, held


def base_name(d):
    """Name without the heading / kit context, quantity and plural s, for the two-names check."""
    n = d.split(" (")[0].lower()
    n = re.sub(r"\s*x\s*\d+$", "", n)
    n = re.sub(r"[^a-z0-9]", "", n)
    return n[:-1] if n.endswith("s") else n


def read(pdf, first, last, maker):
    doc = pymupdf.open(pdf)
    pl = pdfplumber.open(pdf)
    res = {}
    held_all = {}
    for tag, getter in (("a", lambda i: lines_a(doc[i])), ("b", lambda i: lines_b(pl.pages[i]))):
        rows, held = [], []
        for i in range(first - 1, last):
            for bl in blocks(getter(i)):
                r, h = rows_of(bl, maker, i + 1)
                rows += r; held += h
        res[tag] = rows; held_all[tag] = held
    return doc.page_count, res, held_all


def main(pdf, outp, rng, maker="Thetford"):
    first, last = map(int, rng.split("-"))
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    pages, res, held = read(pdf, first, last, maker)
    ka = [tuple(r) for r in res["a"]]
    kb = [tuple(r) for r in res["b"]]
    sa, sb = set(ka), set(kb)
    agree = [r for r in ka if r in sb]
    by = collections.OrderedDict()
    for pg, num, d in agree:
        by.setdefault(num, []).append((pg, d))
    rows, hold = [], [list(h) for h in held["a"]]
    for num, occ in by.items():
        names = {base_name(d) for _, d in occ}
        if len(names) > 1:
            hold.append([occ[0][0], num, " | ".join(sorted({d for _, d in occ})), "printed with two different names"])
            continue
        pg, d = occ[0]
        rows.append([pg, num, d])
    lines = ["%d|%d|%s|%s|0" % (pg, i + 1, num, d[:200]) for i, (pg, num, d) in enumerate(rows)]
    out = {"doc": sha, "pages": pages, "agree": sa == sb and bool(lines),
           "diffs": {"a_only": sorted(sa - sb), "b_only": sorted(sb - sa)}, "held": hold, "numbers": len(lines),
           "sections": {"0": "Midland Chandlers (Arleigh Group) Equipment Catalogue Issue 24: %s numbers printed by the distributor"
                        " (titles / headings naming %s); distributor stock codes not loaded" % (maker, maker)},
           "rows": "\n".join(lines)}
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=0)
    print(json.dumps({"sha16": sha[:16], "agree": out["agree"], "numbers": len(lines), "held": len(hold),
                      "a_only": out["diffs"]["a_only"][:6], "b_only": out["diffs"]["b_only"][:6]}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:5])
