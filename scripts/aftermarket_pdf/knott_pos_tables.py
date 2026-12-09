"""Knott "Ersatzteile und Zubehör für Anhänger" spare-parts catalogue 2021 (German): one exploded drawing per brake
type ("Bremstyp: 20-4320 / Bremsgröße: 200x35 Spr. B. / Ausführung: Schrägkugellager") with one or two side-by-side
tables  Pos | Bezeichnung | Bestellnummer  (header "Bestell- / nummer" on two lines; a table may restart under a new
header further down the page). A description may wrap to a second line ("Bremsnabe 100x4/M12" / "Höhe: 72mm"); the
Pos and the order number sit on the vertical centre of the cell.

Geometry (both passes): every "Pos" word with a "Bezeichnung" word on its line opens a table; the order-number column
starts at the "Bestell-" word right of Bezeichnung; the table runs right to the next table's Pos column (or the page
edge) and down to the next header in the same columns. A row is a Pos number (1-3 digits) with an order-number-shaped
word on its line; description lines are given to the nearest row centre within 9 pt. Rows without an order number are
not rows. Section = the page's Bremstyp / Bremsgröße / Ausführung lines (or "page N").
Pass A pymupdf words, pass B pdfplumber words; only rows both passes give identically are returned. The table-of-
contents pages use a private font encoding for their headings and have no Pos / Bezeichnung tables, so they give no rows.
usage: python3 -I knott_pos_tables.py <pdf> <out.json> "<document label>"
"""
import hashlib
import json
import re
import sys

import pdfplumber
import pymupdf

NUM = re.compile(r"^(?=.*\d)[A-Z0-9][A-Z0-9./-]{3,19}$")
POS = re.compile(r"^\d{1,3}$")
# 9 Dec 2026: English Knott sheets (Trailer Lowering Systems) head the table "Pos | Description | Part Nº"; their
# "order separately" rows print length templates (404137.XXX, 33921-1.XX) - never part numbers.
DESC_HEAD = ("Bezeichnung", "Description")
TEMPLATE = re.compile(r"(?:\.X+|X{2,})$")


def norm(s):
    s = " ".join(s.split())
    return s.replace("( ", "(").replace(" )", ")")


def tables(words, width):
    """words: (x0, top, x1, bottom, text). Returns list of tables (x_pos, x_desc, x_num, x_right, y_top, y_bottom)."""
    heads = []
    for w in words:
        if w[4] != "Pos":
            continue
        cy = (w[1] + w[3]) / 2
        bez = [v for v in words if v[4] in DESC_HEAD and abs((v[1] + v[3]) / 2 - cy) <= 3 and v[0] > w[0]]
        if not bez:
            continue
        b = min(bez, key=lambda v: v[0])
        best = [v for v in words if (v[4].startswith("Bestell") or v[4] == "Part") and v[0] > b[0]
                and abs((v[1] + v[3]) / 2 - cy) <= 8]
        if not best:
            continue
        n = min(best, key=lambda v: v[0])
        heads.append((w[0], b[0], n[0], w[3]))
    out = []
    for h in heads:
        right = min([g[0] for g in heads if g[0] > h[2]] + [width])
        below = [g[3] for g in heads if abs(g[0] - h[0]) < 5 and g[3] > h[3] + 5]
        bottom = min(below) - 12 if below else 1e9
        out.append((h[0], h[1], h[2], right, h[3], bottom))
    return out


def read(words, width):
    rows = []
    for x_pos, x_desc, x_num, x_right, top, bottom in tables(words, width):
        inside = [w for w in words if top + 0.5 < w[1] and w[3] < bottom and x_pos - 3 <= w[0] < x_right - 3]
        anchors = []
        for w in inside:
            if w[0] < x_desc - 2 and POS.match(w[4]):
                cy = (w[1] + w[3]) / 2
                nums = [v for v in inside if v[0] >= x_num - 14 and abs((v[1] + v[3]) / 2 - cy) <= 2.5]
                if len(nums) == 1 and NUM.match(nums[0][4]) and not TEMPLATE.search(nums[0][4]):
                    anchors.append([cy, w[4], nums[0][4], []])
        if not anchors:
            continue
        for w in inside:
            if x_desc - 2 <= w[0] < x_num - 14:
                cy = (w[1] + w[3]) / 2
                a = min(anchors, key=lambda r: abs(r[0] - cy))
                if abs(a[0] - cy) <= 9:
                    a[3].append(w)
        for cy, pos, num, ws in sorted(anchors, key=lambda r: (r[0])):
            ws = sorted(ws, key=lambda v: (round((v[1] + v[3]) / 2), v[0]))
            desc = norm(" ".join(v[4] for v in ws))
            if desc:
                rows.append((pos, num, desc))
    return rows


def section(text, pno):
    parts = []
    for key in ("Bremstyp", "Bremsgröße", "Ausführung"):
        m = re.search(key + r":\s*([^\n]+)", text)
        if m:
            parts.append(f"{key}: {norm(m.group(1))}")
    return ", ".join(parts) if parts else f"page {pno}"


def main(pdf, out, label):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    doc = pymupdf.open(pdf)
    rows, diffs, sections, seen = [], [], {}, {}
    numcol_tokens = 0
    with pdfplumber.open(pdf) as pl:
        for pno in range(doc.page_count):
            pg = doc[pno]
            wa = [tuple(w[:5]) for w in pg.get_text("words")]
            a = read(wa, pg.rect.width)
            pp = pl.pages[pno]
            wb = [(w["x0"], w["top"], w["x1"], w["bottom"], w["text"]) for w in pp.extract_words(x_tolerance=1.5)]
            b = read(wb, pp.width)
            if set(a) != set(b):
                diffs.append({"page": pno + 1, "only_a": sorted(set(a) - set(b))[:6], "only_b": sorted(set(b) - set(a))[:6]})
            sec_label = f"{label}: {section(pg.get_text(), pno + 1)}"
            sec = next((k for k, v in sections.items() if v == sec_label), None)
            if sec is None and a:
                sec = str(len(sections)); sections[sec] = sec_label
            k = 0
            for pos, num, desc in a:
                if (pos, num, desc) in b:
                    k += 1
                    rows.append([pno + 1, k, num, desc, pos, sec])
    # one number, one description: collapse repeats (same number + description on later pages) to the first row
    descs = {}
    for r in rows:
        descs.setdefault(r[2], set()).add(r[3])
    held = sorted(n for n, s in descs.items() if len(s) > 1)
    first, extra = {}, {}
    for r in rows:
        if r[2] in held:
            continue
        key = (r[2], r[3])
        if key in first:
            extra[key] += 1
        else:
            first[key] = r; extra[key] = 0
    out_rows, cnt = [], {}
    for key, r in first.items():
        cnt[r[0]] = cnt.get(r[0], 0) + 1
        more = f"; also on {extra[key]} more drawing page(s)" if extra[key] else ""
        out_rows.append(f"{r[0]}|{cnt[r[0]]}|{r[2]}|{r[3]} (Pos {r[4]}{more})|{r[5]}")
    res = {"doc": sha, "pages": doc.page_count, "agree": not diffs, "diffs": diffs, "sections": sections,
           "held_two_descriptions": {n: sorted(descs[n]) for n in held}, "rows_read": len(rows),
           "rows": "\n".join(out_rows)}
    json.dump(res, open(out, "w"), ensure_ascii=False)
    print(json.dumps({"doc": sha[:16], "agree": not diffs, "rows_read": len(rows), "rows": len(out_rows),
                      "held": len(held), "diffs": diffs[:2]}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
