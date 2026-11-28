"""Extra holds for thetford_eu_spare_list.py output before it becomes a supplied drop (28 Nov 2026).

thetford_eu_spare_list.py matches several numbers in one cell to "their own item line".  On the T2000-series
compressor-fridge lists that is wrong: a shaded cell over items 6-9 prints a struck-through old number (692751) above
the current one (692904), and both belong to the whole hinge set, not to item 7 / items 8-9.  Sub-rows with a serial or
production-date range also lose the item name ("ExxxxDWxxxxx ...", "Production date: >20-08-2026").

This guard holds (never rewrites) a row when
  1. another part-like number sits in the same number column with no black rule between the two (same cell);
  2. its description is a serial / production-date sub-row ("Production date", "Serial", E...DW..., starts with < > ≥ ≤);
  3. the number is the model name printed in the page header (T1090 "Identification label");
  4. a description segment is a fragment (starts lower-case: "one switch (50569)"), starts with a bracket moved in
     front of the item name by a wrapped cell ("(incl. 2x clamps) Hose discharge"), or is a "Coming soon" note.
usage: python3 -I thetford_eu_cell_guard.py <pdf> <reader.json> <out.json>
"""
import json
import re
import sys

import pymupdf

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from thetford_eu_spare_list import NUMRE, hairlines  # noqa: E402

SUBROW = re.compile(r"Production date|Serial|\bE[0-9A-Zx#]{3,}DW|^\s*[<>≥≤]")


def number_boxes(page):
    return [w for w in page.get_text("words") if NUMRE.match(w[4].strip("()*,;")) and sum(c.isdigit() for c in w[4]) >= 5]


def same_cell_neighbours(page, word, boxes, rules):
    out = []
    for o in boxes:
        if o is word or o[4] == word[4]:
            continue
        if min(word[2], o[2]) - max(word[0], o[0]) < 5:  # not the same column
            continue
        y_a, y_b = sorted(((word[1] + word[3]) / 2, (o[1] + o[3]) / 2))
        if y_b - y_a > 60:
            continue
        xa, xb = max(word[0], o[0]), min(word[2], o[2])
        ruled = any(y_a < (y0 + y1) / 2 < y_b and x0 <= xa and x1 >= xb for k, x0, x1, y0, y1 in rules if k == "black")
        if not ruled:
            out.append(o[4])
    return out


def guard(pdf, rj):
    doc = pymupdf.open(pdf)
    keep, held = [], []
    cache = {}
    for line in rj["rows"].splitlines():
        pg, n, num, desc, sec = line.split("|")
        pg = int(pg)
        if pg not in cache:
            page = doc[pg - 1]
            cache[pg] = (page, number_boxes(page), hairlines(page), page.get_text("text").split("\n")[0])
        page, boxes, rules, head = cache[pg]
        own = desc.rsplit(" (", 1)[0]
        why = None
        segs = [x.strip() for x in own.split("; ")]
        if SUBROW.search(own):
            why = "serial / production-date sub-row (item name not on the row)"
        elif any(x[:1] == "(" or x[:1].islower() for x in segs):
            why = "description fragment or wrapped-cell word order ('%s')" % next(x for x in segs if x[:1] == "(" or x[:1].islower())
        elif any(x.lower().startswith("coming soon") for x in segs):
            why = "'Coming soon' note inside the number cell"
        elif re.fullmatch(r"[A-Z]\d{3,5}[A-Z]?", num) and num in head:
            why = "model name, not a part number"
        else:
            ws = [w for w in boxes if w[4].strip("()*,;") == num]
            for w in ws:
                nb = same_cell_neighbours(page, w, boxes, rules)
                if nb:
                    why = "two numbers in one cell (%s): item assignment ambiguous" % ", ".join(sorted(set(nb)))
                    break
        if why:
            held.append({"page": pg, "number": num, "description": desc, "why": why})
        else:
            keep.append(line)
    out = dict(rj)
    lines, per_page = [], {}
    for l in keep:  # renumber within each page, as the reader does
        pg = int(l.split("|")[0]); per_page[pg] = per_page.get(pg, 0) + 1
        lines.append("%d|%d|%s" % (pg, per_page[pg], "|".join(l.split("|")[2:])))
    out["rows"] = "\n".join(lines)
    out["guard_held"] = held
    return out


if __name__ == "__main__":
    o = guard(sys.argv[1], json.load(open(sys.argv[2])))
    json.dump(o, open(sys.argv[3], "w"), ensure_ascii=False)
    print(json.dumps({"kept": len(o["rows"].splitlines()), "held": o["guard_held"]}, ensure_ascii=False))
